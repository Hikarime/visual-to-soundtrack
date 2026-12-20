"""RAG evaluation: retrieval metrics for two strategies, and three answer runs per question.

Calls the service layer directly (the public /api/qa keeps its normal configuration). Needs Qdrant
running and GEMINI_API_KEY in .env.

    .venv\\Scripts\\python.exe eval\\rag_eval.py               # retrieval + answers
    .venv\\Scripts\\python.exe eval\\rag_eval.py --retrieval   # retrieval metrics only (no answers)
    .venv\\Scripts\\python.exe eval\\rag_eval.py --report      # summary from saved results and scores

Outputs in eval/results/:
- rag_retrieval.json   per question and strategy: retrieved chunk ids and metrics
- rag_answers.json     every answer run (text, citations, flags, retries, model)
- rag_grading.md       grading sheet: answers in shuffled order, run labels hidden
- rag_scores.json      filled in by hand from the grading sheet (correctness, citation support); it records the
                       SHA-256 of the rag_answers.json it was graded on, and is only summarised for that file

Strategies compared (the whole strategy, not the filter alone):
- licence-aware: licences detected in the question, their names written into the query, passages from
  those licences' own deed/legal code (3 for one licence, 2 each for two) + general documents (what the app uses)
- full collection: plain vector top-5 over all chunks with the raw question
"""

from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.services import rag  # noqa: E402

QUESTIONS = json.loads((ROOT / "eval/rag_questions.json").read_text(encoding="utf-8"))["questions"]
OUT = ROOT / "eval/results"
RUNS = 3
SEED = 7


LICENCE_OF = {c["chunk_id"]: c.get("license") for c in rag._load_chunk_file()[1]}


def retrieval_metrics(ids: list[str], evidence: list[list[str]], licenses: set[str]) -> dict:
    """Hit@5: any evidence group found. MRR@5: 1/rank of the first passage that satisfies a group.
    Recall@5: share of evidence groups found. All-hit: every group found. Wrong licence@5: share of passages
    from a licence-specific document of a licence the question does not ask about (questions naming a licence)."""
    found = [any(c in ids for c in group) for group in evidence]
    ranks = [i + 1 for i, c in enumerate(ids) if any(c in group for group in evidence)]
    wrong = sum(1 for c in ids if LICENCE_OF.get(c) and LICENCE_OF[c] not in licenses) / len(ids) if licenses else None
    return {"hit@5": float(any(found)), "mrr@5": 1 / ranks[0] if ranks else 0.0,
            "recall@5": sum(found) / len(evidence), "all_hit": float(all(found)), "wrong_licence@5": wrong}


def run_retrieval() -> list[dict]:
    rows = []
    for q in QUESTIONS:
        if not q["evidence"]:
            continue
        query, licenses = rag.licence_query(q["question"])
        strategies = {"licence-aware": rag.retrieve(query, licenses=licenses or None),
                      "full collection": rag.retrieve(q["question"])}
        for name, passages in strategies.items():
            ids = [p["chunk_id"] for p in passages]
            rows.append({"id": q["id"], "type": q["type"], "strategy": name, "licenses": sorted(licenses),
                         "retrieved": ids, **retrieval_metrics(ids, q["evidence"], licenses)})
            print(f"  {q['id']} {name:16} {rows[-1]['recall@5']:.2f}  {ids}", flush=True)
    return rows


def run_answers() -> list[dict]:
    rows = []
    for q in QUESTIONS:
        for run in range(1, RUNS + 1):
            start = time.time()
            try:
                out = rag.answer(q["question"])
                rows.append({"id": q["id"], "run": run, "seconds": round(time.time() - start, 1), "answer": out["answer"],
                             "citations": out["citations"], "insufficient_context": out["insufficient_context"],
                             "citation_retries": out["citation_retries"], "model": out["model"],
                             "retrieved": [r["chunk_id"] for r in out["retrieved"]]})
            except Exception as e:  # keep the run and record the failure
                rows.append({"id": q["id"], "run": run, "error": f"{type(e).__name__}: {e}"})
            print(f"  {q['id']} run {run}: {rows[-1].get('seconds', 'error')}", flush=True)
    return rows


def grading_sheet(answers: list[dict]) -> str:
    """All answers in a fixed random order; run numbers hidden behind sheet labels."""
    rng = random.Random(SEED)
    order = [a for a in answers if "answer" in a]
    rng.shuffle(order)
    by_id = {q["id"]: q for q in QUESTIONS}
    chunks = {c["chunk_id"]: c for c in rag._load_chunk_file()[1]}
    lines = ["# RAG grading sheet", "", "Score each item with the rules in `eval/rag_questions.json` and record it in "
             "`rag_scores.json` under its label.", ""]
    for i, a in enumerate(order, 1):
        q = by_id[a["id"]]
        lines += [f"## A{i:02d} — {q['id']} ({q['type']})", f"**Question:** {q['question']}", "",
                  f"**Points:** {'; '.join(q['points'])}", f"**Unacceptable:** {'; '.join(q['errors'])}", "",
                  f"**Answer** (insufficient_context: {a['insufficient_context']}):", "", a["answer"], ""]
        for c in a["citations"]:
            # the whole passage: a cut-off one can hide the sentence that supports the claim
            text = chunks.get(a["retrieved"][c["ref"] - 1], {}).get("text", "").replace("\n", " ")
            lines += [f"- [{c['ref']}] {c['title']} — {c['section']}: {text}"]
        lines += [""]
    return "\n".join(lines), {f"A{i:02d}": (a["id"], a["run"]) for i, a in enumerate(order, 1)}


def answers_sha256() -> str:
    """Hash of the answers' content (not the file bytes), so line endings or indentation do not matter."""
    content = json.loads((OUT / "rag_answers.json").read_text(encoding="utf-8"))
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def report() -> None:
    retrieval = json.loads((OUT / "rag_retrieval.json").read_text(encoding="utf-8"))
    answers = json.loads((OUT / "rag_answers.json").read_text(encoding="utf-8"))
    print("Retrieval (questions with evidence):")
    for strategy in ["licence-aware", "full collection"]:
        rows = [r for r in retrieval["rows"] if r["strategy"] == strategy]
        means = {m: statistics.mean(r[m] for r in rows) for m in ["hit@5", "mrr@5", "recall@5", "all_hit"]}
        two = [r["recall@5"] for r in rows if r["type"] == "two licences"]
        wrong = [r["wrong_licence@5"] for r in rows if r["wrong_licence@5"] is not None]
        print(f"  {strategy:16}", "  ".join(f"{k} {v:.2f}" for k, v in means.items()),
              f"| two-licence recall@5 {statistics.mean(two):.2f} | wrong-licence passages {statistics.mean(wrong):.2f}")
    ok = [a for a in answers["rows"] if "answer" in a]
    print(f"Answers: {len(ok)}/{len(answers['rows'])} completed; citation retries {sum(a['citation_retries'] for a in ok)}; "
          f"answers left without citations {sum(1 for a in ok if not a['citations'])}; "
          f"median {statistics.median(a['seconds'] for a in ok):.1f} s")
    out_scope = [a for a in ok if not next(q for q in QUESTIONS if q["id"] == a["id"])["evidence"]]
    print(f"Out-of-scope runs flagged insufficient: {sum(a['insufficient_context'] for a in out_scope)}/{len(out_scope)}")
    scores_path = OUT / "rag_scores.json"
    graded = json.loads(scores_path.read_text(encoding="utf-8")) if scores_path.exists() else None
    if graded and graded.get("answers_sha256") != answers_sha256():
        print("Correctness: not graded yet for these answers (rag_scores.json belongs to an earlier run)")
    elif graded:
        scores = graded["scores"]
        corr = [s["correctness"] for s in scores.values()]
        sup = sum(s["citations_supported"] for s in scores.values())
        total = sum(s["citations_total"] for s in scores.values())
        print(f"Correctness: mean {statistics.mean(corr):.2f}/2, full marks {sum(c == 2 for c in corr)}/{len(corr)}, "
              f"unacceptable errors {sum(c == 0 for c in corr)}; citations supported {sup}/{total}")


def main() -> None:
    if "--report" in sys.argv:
        report()
        return
    rag.ensure_index()
    if "--retrieval" in sys.argv:
        (OUT / "rag_retrieval.json").write_text(json.dumps({"rows": run_retrieval()}, indent=1), encoding="utf-8")
        report()
        return
    OUT.mkdir(parents=True, exist_ok=True)
    print("retrieval:")
    (OUT / "rag_retrieval.json").write_text(json.dumps({"rows": run_retrieval()}, indent=1), encoding="utf-8")
    print("answers:")
    answers = run_answers()
    (OUT / "rag_answers.json").write_text(json.dumps({"rows": answers}, indent=1, ensure_ascii=False), encoding="utf-8")
    sheet, labels = grading_sheet(answers)
    (OUT / "rag_grading.md").write_text(sheet, encoding="utf-8")
    (OUT / "rag_grading_labels.json").write_text(json.dumps(labels, indent=1), encoding="utf-8")
    report()


if __name__ == "__main__":
    main()
