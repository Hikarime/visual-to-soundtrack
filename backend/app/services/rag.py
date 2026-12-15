"""Retrieval-augmented answers about Creative Commons licenses.

Index: rag/index/chunks.jsonl (chunks + precomputed Gemini embeddings) is loaded into Qdrant on
first start. Query: embed the question -> cosine top-k in Qdrant -> Gemini answers only from the
retrieved passages plus the app's labelled export rules, citing passages by number.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import time
import uuid
from functools import lru_cache

from google.genai import types
from pydantic import BaseModel
from qdrant_client import QdrantClient, models

from app.config import get_settings
from app.services import licensing, llm

log = logging.getLogger(__name__)
TOP_K = 5
REF = re.compile(r"\[(\d+)\]")

SYSTEM = (
    "You answer questions about Creative Commons licenses for a soundtrack app.\n"
    "Use ONLY the numbered passages and the APP RULES given below.\n"
    "- Statements about what a license itself allows must cite passages as [1], [2], ...\n"
    "- Statements about what this app lets users export must cite [APP RULES].\n"
    "- If the passages do not contain the answer, say so and set insufficient_context to true.\n"
    "- Be concise (at most 6 sentences). This is not legal advice."
)


class IndexConfigError(RuntimeError):
    """The precomputed index does not match the configured embedding model or dimension."""


class RAGUnavailable(RuntimeError):
    """The vector database could not be reached or loaded."""


class _Answer(BaseModel):
    answer: str
    cited_passages: list[int]
    insufficient_context: bool


@lru_cache
def qdrant() -> QdrantClient:
    return QdrantClient(url=get_settings().qdrant_url, timeout=10)


@lru_cache
def _load_chunk_file() -> tuple[dict, list[dict], str]:
    raw = get_settings().rag_chunks_path.read_bytes()
    lines = raw.decode("utf-8").splitlines()
    fingerprint = hashlib.sha256(raw).hexdigest()[:12]
    return json.loads(lines[0])["meta"], [json.loads(line) for line in lines[1:]], fingerprint


def collection_name() -> str:
    """The collection name includes the index file's fingerprint, so a rebuilt index is never mixed
    with an old collection."""
    return f"{get_settings().qdrant_collection}_{_load_chunk_file()[2]}"


_ready = False


def _drop_old_collections(client: QdrantClient, current: str) -> None:
    """Delete collections built from older index files (same prefix + 12-hex fingerprint, or no suffix)."""
    old = re.compile(re.escape(get_settings().qdrant_collection) + r"(_[0-9a-f]{12})?")
    for c in client.get_collections().collections:
        if c.name != current and old.fullmatch(c.name):
            client.delete_collection(c.name)


def ensure_index(attempts: int = 10, wait_s: float = 3.0) -> int:
    """Make sure Qdrant holds the precomputed index; (re)load it when missing, incomplete or stale.

    Retries while Qdrant is still starting. Point IDs are deterministic, so re-loading is idempotent.
    """
    global _ready
    s = get_settings()
    meta, chunks, fingerprint = _load_chunk_file()
    if meta["embedding_model"] != s.gemini_embedding_model or meta["dim"] != s.embedding_dim:
        raise IndexConfigError(f"index was built with {meta}, but the app is configured for "
                               f"{s.gemini_embedding_model} / {s.embedding_dim}; rebuild rag/index")
    name = f"{s.qdrant_collection}_{fingerprint}"
    for attempt in range(1, attempts + 1):
        try:
            client = qdrant()
            if client.collection_exists(name):
                if client.count(name).count == len(chunks):
                    _ready = True
                    return len(chunks)
                client.delete_collection(name)  # incomplete: reload
            client.create_collection(
                name,
                vectors_config=models.VectorParams(size=meta["dim"], distance=models.Distance.COSINE),
            )
            client.upsert(name, points=[
                models.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL, c["chunk_id"])),
                                   vector=c["vector"], payload={k: v for k, v in c.items() if k != "vector"})
                for c in chunks
            ])
            log.info("loaded %d chunks into Qdrant (%s)", len(chunks), meta)
            _drop_old_collections(client, name)
            _ready = True
            return len(chunks)
        except Exception as e:
            if attempt == attempts:
                raise RAGUnavailable(f"Qdrant not available: {e}") from e
            log.info("Qdrant not ready (%s), retrying in %.0fs", e, wait_s)
            time.sleep(wait_s)
    return 0


def retrieve(question: str, k: int = TOP_K) -> list[dict]:
    global _ready
    if not _ready:
        ensure_index(attempts=1)  # loads the index if Qdrant came up after the API
    vector = llm.embed([question], task_type="RETRIEVAL_QUERY")[0]
    try:
        hits = qdrant().query_points(collection_name(), query=vector, limit=k, with_payload=True).points
    except Exception as e:
        _ready = False  # re-check (and reload if needed) on the next request
        raise RAGUnavailable(f"Qdrant query failed: {e}") from e
    return [{**h.payload, "score": round(h.score, 4)} for h in hits]


def answer(question: str) -> dict:
    passages = retrieve(question)
    context = "\n\n".join(
        f"[{i}] {p['title']} — {p['section']}\n{p['text']}" for i, p in enumerate(passages, 1)
    )
    prompt = f"QUESTION: {question}\n\nPASSAGES:\n{context}\n\n[APP RULES]\n{licensing.APP_RULES}"
    resp = llm.generate(prompt, types.GenerateContentConfig(
        system_instruction=SYSTEM, response_mime_type="application/json", response_schema=_Answer, temperature=0.2,
    ))
    parsed = resp.parsed
    if not isinstance(parsed, _Answer) or not parsed.answer.strip():
        raise llm.LLMUnavailable("the model returned no usable answer")

    # Citation integrity: the references in the text are the source of truth; drop any that do not
    # point to a retrieved passage, both from the text and from the citation list.
    valid = range(1, len(passages) + 1)
    had_invalid = any(int(r) not in valid for r in REF.findall(parsed.answer))
    text = REF.sub(lambda m: m.group(0) if int(m.group(1)) in valid else "", parsed.answer)
    text = re.sub(r"\s+([.,;])", r"\1", re.sub(r" {2,}", " ", text)).strip()
    refs = sorted({int(r) for r in REF.findall(text)})
    # A license claim with no valid passage behind it is not trusted.
    insufficient = (parsed.insufficient_context
                    or (not refs and "[APP RULES]" not in text)
                    or (had_invalid and not refs))  # a license claim lost its only evidence
    return {
        "answer": text,
        "citations": [{"ref": r, "title": passages[r - 1]["title"], "section": passages[r - 1]["section"],
                       "url": passages[r - 1]["url"]} for r in refs],
        "insufficient_context": insufficient,
        "retrieved": [{"ref": i, "chunk_id": p["chunk_id"], "title": p["title"], "section": p["section"],
                       "score": p["score"]} for i, p in enumerate(passages, 1)],
        "model": resp.model_version,
    }
