"""Retrieval-augmented answers about Creative Commons licenses.

Index: rag/index/chunks.jsonl (chunks + precomputed Gemini embeddings) is loaded into Qdrant on
first start. Query: embed the question -> cosine top-k in Qdrant -> the chat model answers only from the
retrieved passages plus the app's labelled export rules, citing passages by number.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import threading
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
REF = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")  # [1] or [1, 2]
_MIXED = re.compile(r"\[((?:\d+|APP RULES)(?:\s*,\s*(?:\d+|APP RULES))+)\]")


def split_mixed_markers(text: str) -> str:
    """'[2, APP RULES]' -> '[2] [APP RULES]', so the numbers are parsed like any other citation."""
    return _MIXED.sub(lambda m: " ".join(f"[{p.strip()}]" for p in m.group(1).split(","))
                      if "APP RULES" in m.group(1) else m.group(0), text)


def _numbers(group: str) -> list[int]:
    return [int(n) for n in group.split(",")]

SYSTEM = (
    "You answer questions about Creative Commons licenses for a soundtrack app.\n"
    "Use ONLY the numbered passages and the APP RULES given below.\n"
    "- Statements about what a license itself allows must cite passages as [1], [2], ...\n"
    "- Statements about what this app lets users export must cite [APP RULES].\n"
    "- If the question names a licence in [brackets], answer about that licence, relying first on its own "
    "deed or legal code passages.\n"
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


@llm.shared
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


def retry_index_in_background(interval_s: float = 10.0) -> threading.Thread:
    """Keep trying to load the index after a failed start-up (Qdrant came up late), so the app becomes ready
    without a restart. Stops on success, or on an index built for another embedding configuration."""
    def run() -> None:
        while True:
            try:
                ensure_index(attempts=1)
                log.info("RAG index loaded after a delayed start")
                return
            except RAGUnavailable as e:
                log.info("RAG index still not ready (%s); retrying in %.0fs", e, interval_s)
            except IndexConfigError as e:
                log.error("RAG index cannot be used: %s", e)
                return
            time.sleep(interval_s)

    thread = threading.Thread(target=run, name="rag-index-retry", daemon=True)
    thread.start()
    return thread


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


# The legal codes of the CC licences are nearly identical, so a question about one licence must only
# retrieve that licence's own documents (plus general documents such as the FAQ).
# "(?![a-z])" ends a name before a version ("BY-NC4.0") but not inside a word ("CC BY samples").
LICENSE_PATTERNS = {
    # NC-SA / NC-ND have no documents of their own here: they match both of their parts.
    "CC-BY-NC-4.0": r"\bBY[ -]?NC(?![a-z])|non-?commercial licen[cs]e",
    "CC-BY-SA-4.0": r"\bBY[ -]?SA(?![a-z])|\bNC[ -]?SA(?![a-z])|share-?alike",
    "CC-BY-ND-4.0": r"\bBY[ -]?ND(?![a-z])|\bNC[ -]?ND(?![a-z])|no-?deriv",
    "CC0-1.0": r"\bCC[ -]?0\b|\bCC[ -]?zero\b",
    "CC-BY-4.0": r"\bCC[ -]?BY(?![a-z])(?![ -]?(NC|SA|ND)(?![a-z]))|\battribution 4\.0\b",
}


LICENSE_NAMES = {"CC-BY-4.0": "CC BY 4.0", "CC-BY-NC-4.0": "CC BY-NC 4.0", "CC-BY-SA-4.0": "CC BY-SA 4.0",
                 "CC-BY-ND-4.0": "CC BY-ND 4.0", "CC0-1.0": "CC0 1.0"}
OWN_DOCS_K = 3  # with a licence named: passages from its own deed/legal code, plus general guidance
COMPOUND = re.compile(r"\bNC[ -]?(SA|ND)(?![a-z])", re.I)  # licences without their own documents in this index


def detect_licenses(text: str) -> set[str]:
    """Licence codes named in a question or a licence string such as 'CC BY 4.0' or 'CC-BY-NC-4.0'."""
    return {code for code, pattern in LICENSE_PATTERNS.items() if re.search(pattern, text, re.I)}


def _search(vector: list[float], flt, limit: int) -> list[dict]:
    global _ready
    try:
        hits = qdrant().query_points(collection_name(), query=vector, query_filter=flt, limit=limit,
                                     with_payload=True).points
    except Exception as e:
        _ready = False  # re-check (and reload if needed) on the next request
        raise RAGUnavailable(f"Qdrant query failed: {e}") from e
    return [{**h.payload, "score": round(h.score, 4)} for h in hits]


def retrieve(question: str, k: int = TOP_K, licenses: set[str] | None = None) -> list[dict]:
    """Top-k passages. With licences named, each licence gets its own slots from its own deed and legal code
    (all OWN_DOCS_K for one licence; with several, the slots are shared evenly so none is crowded out), and the
    rest come from general documents, so another licence's near-identical text is never used."""
    if not _ready:
        ensure_index(attempts=1)  # loads the index if Qdrant came up after the API
    vector = llm.embed([question], task_type="RETRIEVAL_QUERY")[0]
    if not licenses:
        return _search(vector, None, k)
    codes = sorted(licenses)
    per_licence = OWN_DOCS_K if len(codes) == 1 else max(1, (k - 1) // len(codes))
    own: list[dict] = []
    for code in codes:
        flt = models.Filter(must=[models.FieldCondition(key="license", match=models.MatchAny(any=[code]))])
        own += _search(vector, flt, per_licence)
    rest = k - len(codes) * per_licence
    if rest <= 0:  # all five licences named: one passage each fills every slot, and Qdrant rejects a limit of 0
        return own[:k]
    general = models.Filter(must=[models.IsNullCondition(is_null=models.PayloadField(key="license"))])
    return own + _search(vector, general, rest)


def licence_query(question: str, license_code: str | None = None) -> tuple[str, set[str]]:
    """The licences a question is about (from license_code, else from the question) and the search query.
    With a licence, its name is written into the query, so a vague question still targets it."""
    licenses = (detect_licenses(license_code) if license_code else set()) or detect_licenses(question)
    if licenses:
        question = f"[{', '.join(LICENSE_NAMES[c] for c in sorted(licenses))}] {question}"
    return question, licenses


def answer(question: str, license_code: str | None = None) -> dict:
    """Answer from the CC documents. The licence is taken from license_code, else from the question."""
    question, licenses = licence_query(question, license_code)
    passages = retrieve(question, licenses=licenses or None)
    context = "\n\n".join(
        f"[{i}] {p['title']} — {p['section']}\n{p['text']}" for i, p in enumerate(passages, 1)
    )
    prompt = f"QUESTION: {question}\n\nPASSAGES:\n{context}\n\n[APP RULES]\n{licensing.APP_RULES}"
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM, response_mime_type="application/json", response_schema=_Answer, temperature=0.2,
    )
    resp = llm.generate(prompt, config)
    parsed = resp.parsed
    retries = 0
    if isinstance(parsed, _Answer):
        parsed.answer = split_mixed_markers(parsed.answer)
    if (isinstance(parsed, _Answer) and parsed.answer.strip() and not parsed.insufficient_context
            and not REF.search(parsed.answer)):
        # The model sometimes answers from the passages but forgets the [n] markers: ask once more,
        # keeping the first answer if the retry fails (it is then validated, and marked, as usual).
        retries = 1  # counted when the retry is made, whether or not it succeeds
        try:
            retry = llm.generate(prompt + "\n\nREMINDER: mark every statement about a license with the number "
                                 "of the passage it comes from, such as [1].", config)
            if isinstance(retry.parsed, _Answer) and retry.parsed.answer.strip():
                resp, parsed = retry, retry.parsed
                parsed.answer = split_mixed_markers(parsed.answer)
        except llm.LLMUnavailable:
            pass
    if not isinstance(parsed, _Answer) or not parsed.answer.strip():
        raise llm.LLMUnavailable("the model returned no usable answer")

    # Citation integrity: the references in the text are the source of truth; drop any that do not
    # point to a retrieved passage, both from the text and from the citation list.
    valid = range(1, len(passages) + 1)
    had_invalid = any(n not in valid for g in REF.findall(parsed.answer) for n in _numbers(g))

    def keep_valid(m: re.Match) -> str:
        nums = [n for n in _numbers(m.group(1)) if n in valid]
        return "[" + ", ".join(map(str, nums)) + "]" if nums else ""

    text = REF.sub(keep_valid, parsed.answer)
    text = re.sub(r"\s+([.,;])", r"\1", re.sub(r" {2,}", " ", text)).strip()
    refs = sorted({n for g in REF.findall(text) for n in _numbers(g)})
    # A license claim with no valid passage behind it is not trusted.
    insufficient = (parsed.insufficient_context
                    or (not refs and "[APP RULES]" not in text)
                    or (had_invalid and not refs)  # a license claim lost its only evidence
                    or bool(COMPOUND.search(f"{license_code or ''} {question}")))  # no own legal text here
    return {
        "answer": text,
        "citations": [{"ref": r, "title": passages[r - 1]["title"], "section": passages[r - 1]["section"],
                       "url": passages[r - 1]["url"], "license": passages[r - 1].get("license")} for r in refs],
        "insufficient_context": insufficient,
        "retrieved": [{"ref": i, "chunk_id": p["chunk_id"], "title": p["title"], "section": p["section"],
                       "url": p["url"], "score": p["score"]} for i, p in enumerate(passages, 1)],
        "model": resp.model_version,
        "licenses": sorted(licenses),
        "citation_retries": retries,
    }
