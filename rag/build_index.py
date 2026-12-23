"""Build the RAG index offline: CC pages -> clean text -> heading-based chunks -> Gemini embeddings.

Output: rag/index/chunks.jsonl (one chunk per line, with its embedding). The backend loads this
file into Qdrant on first start, so starting the app does not need the embedding API.

Every legal code opens with the same front matter (introduction and notes on using CC licenses). It
says nothing about one licence in particular, so it is kept once, as a general document
("legalcode-notes"), instead of filling each licence's own retrieval slots. Chunk numbers inside each
document stay as they were. Vectors of unchanged chunks are reused from the existing file; only new
or changed chunks are embedded.

Usage:
    .venv\\Scripts\\python.exe rag\\build_index.py
"""

from __future__ import annotations

import json
import re
import sys
import time
from datetime import date
from pathlib import Path

import trafilatura

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from app.config import get_settings  # noqa: E402
from app.services import llm  # noqa: E402

SOURCES = ROOT / "rag" / "sources.json"
DOCS = ROOT / "rag" / "docs"
OUT = ROOT / "rag" / "index" / "chunks.jsonl"
MAX_WORDS = 250
PER_MINUTE = 90
SKIP_SECTIONS = re.compile(r"fundrais|donat|logo and buttons|I love Creative Commons", re.I)
FRONT_MATTER = re.compile(r"^(Introduction|About the license and Creative Commons|Using Creative Commons Public Licenses)")
NOTES = {"doc_id": "legalcode-notes", "title": "CC legal code — notes on using the licenses", "license": None}


def extract_markdown(html: str) -> str:
    text = trafilatura.extract(html, output_format="markdown", include_tables=False, favor_precision=True) or ""
    return re.sub(r"[ \t]+", " ", text)


def sections(markdown: str) -> list[tuple[str, str]]:
    """Split markdown at headings; return (heading path, body) pairs."""
    path: list[str] = []
    out, body = [], []

    def flush():
        text = "\n".join(body).strip()
        if text:
            out.append((" > ".join(path) or "Introduction", text))
        body.clear()

    for line in markdown.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            level = len(m.group(1))
            path[:] = path[: max(level - 2, 0)] + [m.group(2).strip()]
        else:
            body.append(line)
    flush()
    return out


def split_long(text: str) -> list[str]:
    """Split a section into pieces of about MAX_WORDS words at paragraph boundaries (a longer paragraph stays whole)."""
    pieces, current = [], []
    for para in [p for p in re.split(r"\n\s*\n", text) if p.strip()]:
        words = para.split()
        if current and len(" ".join(current).split()) + len(words) > MAX_WORDS:
            pieces.append("\n\n".join(current))
            current = []
        current.append(para)
    if current:
        pieces.append("\n\n".join(current))
    return pieces


def main() -> None:
    src = json.loads(SOURCES.read_text(encoding="utf-8"))
    chunks, notes, seen_notes = [], [], set()
    for doc in src["documents"]:
        md = extract_markdown((DOCS / f"{doc['doc_id']}.html").read_text(encoding="utf-8"))
        n = 0
        for section, body in sections(md):
            if SKIP_SECTIONS.search(section):
                continue
            for piece in split_long(body):
                if len(piece.split()) < 8:
                    continue
                n += 1
                if doc["doc_id"].endswith("-legalcode") and FRONT_MATTER.match(section):
                    key = " ".join(piece.split())
                    if key not in seen_notes:  # identical in every legal code: keep one shared copy
                        seen_notes.add(key)
                        notes.append({**NOTES, "url": doc["url"], "section": section, "text": piece})
                    continue
                chunks.append({
                    "chunk_id": f"{doc['doc_id']}#{n}",
                    "doc_id": doc["doc_id"], "title": doc["title"], "license": doc["license"],
                    "url": doc["url"], "section": section, "text": piece,
                })
        print(f"{doc['doc_id']:18} {n:4} chunks")
    chunks += [{"chunk_id": f"{NOTES['doc_id']}#{i}", **c} for i, c in enumerate(notes, 1)]
    print(f"{NOTES['doc_id']:18} {len(notes):4} chunks (shared legal-code front matter)")

    texts = [f"{c['title']} — {c['section']}\n{c['text']}" for c in chunks]
    previous = {}
    s = get_settings()
    if OUT.exists():  # reuse vectors of unchanged chunks, but only from the same embedding model and size
        lines = OUT.read_text(encoding="utf-8").splitlines()
        old_meta = json.loads(lines[0])["meta"]
        if old_meta.get("embedding_model") == s.gemini_embedding_model and old_meta.get("dim") == s.embedding_dim:
            for line in lines[1:]:
                old = json.loads(line)
                if len(old["vector"]) == s.embedding_dim:
                    previous[f"{old['title']} — {old['section']}\n{old['text']}"] = old["vector"]
    todo = [t for t in texts if t not in previous]
    print(f"reusing {len(texts) - len(todo)} vectors, embedding {len(todo)}")
    for i in range(0, len(todo), PER_MINUTE):  # the free tier allows ~100 embedded texts per minute
        if i:
            time.sleep(62)
        for t, v in zip(todo[i : i + PER_MINUTE], llm.embed(todo[i : i + PER_MINUTE], task_type="RETRIEVAL_DOCUMENT")):
            previous[t] = v
    vectors = [previous[t] for t in texts]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    meta = {"embedding_model": get_settings().gemini_embedding_model, "dim": get_settings().embedding_dim,
            "built_on": date.today().isoformat()}
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(json.dumps({"meta": meta}) + "\n")
        for c, v in zip(chunks, vectors):
            f.write(json.dumps({**c, "vector": [round(x, 6) for x in v]}) + "\n")
    print(f"wrote {len(chunks)} chunks to {OUT.relative_to(ROOT)} ({meta})")


if __name__ == "__main__":
    main()
