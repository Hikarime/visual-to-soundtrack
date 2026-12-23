"""One soundtrack request followed end to end through the public API, for the report's worked example.

    python eval/worked_example.py [--api http://localhost:8000] [--image frontend/public/samples/melancholy.jpg]

Records every step (image reading -> target -> predictions for every eligible track -> ranking -> agent tool
calls -> cited licence conditions -> saved record -> video export) and checks that the pieces agree: the target
is the weighted average of the mood anchors, and the agent's five picks are the five eligible tracks whose
predicted emotion is nearest the target. Writes eval/results/worked_example.json and .md.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "eval" / "results"
SAMPLES = ROOT / "frontend" / "public" / "samples"
RECOMMEND = "Please recommend a soundtrack for this image and explain the license conditions of your picks."


def sample_credit(image: Path) -> str:
    """The credit of a bundled sample (frontend/public/samples/sources.json), or "" for any other image."""
    if image.resolve().parent != SAMPLES.resolve():
        return ""
    listed = json.loads((SAMPLES / "sources.json").read_text(encoding="utf-8"))["images"]
    s = next(x for x in listed if x["file"] == image.name)
    return f"{s['title']}, {s['creator']}. {s['license']}. Source: {s['source']}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://localhost:8000")
    ap.add_argument("--image", default=str(ROOT / "frontend" / "public" / "samples" / "melancholy.jpg"))
    ap.add_argument("--use", default="noncommercial")
    ap.add_argument("--confirm-image-rights", action="store_true",
                    help="needed to export a video of an image other than the bundled samples")
    args = ap.parse_args()
    api = httpx.Client(base_url=args.api, timeout=300)
    health = api.get("/api/health").json()
    moods = api.get("/api/moods").json()
    tracks = {t["track_id"]: t for t in api.get("/api/tracks").json()}

    # 1. upload: the chat model reads the image into weighted mood words
    t0 = time.perf_counter()
    image = Path(args.image)
    project = api.post("/api/projects", files={"image": (image.name, image.read_bytes(), "image/jpeg")},
                       data={"intent": "", "use": args.use, "image_credit": sample_credit(image)}).raise_for_status().json()
    analysis_s = time.perf_counter() - t0
    a = project["analysis"]
    words = a["intent_moods"] or a["image_moods"]
    total = sum(m["weight"] for m in words)
    target = {d: round(sum(moods[m["word"]][d] * m["weight"] for m in words) / total, 3) for d in ("valence", "arousal")}
    assert target == {k: round(v, 3) for k, v in a["target"].items()}, (target, a["target"])

    # 2. the prediction API for every track (the agent's tool does the same for the tracks eligible for the use)
    preds = api.post("/api/predict", json={"track_ids": list(tracks)}).raise_for_status().json()["predictions"]

    # 3. the agent request
    t0 = time.perf_counter()
    run = api.post("/api/agent", json={"message": RECOMMEND, "project_id": project["project_id"]}).raise_for_status().json()
    agent_s = time.perf_counter() - t0
    rec = run["recommendations"]
    excluded = {e["track_id"] for e in rec["excluded"]}
    # the app's export rules, applied independently: CC BY and CC0 for any use, CC BY-NC only for non-commercial use
    allowed = lambda code: code in ("CC0-1.0", "CC-BY-4.0") or (code == "CC-BY-NC-4.0" and args.use != "commercial")
    assert excluded == {t for t, tr in tracks.items() if not allowed(tr["license"]["code"])}, excluded
    assert {p["track_id"] for p in preds} == set(tracks), "every catalog track has a prediction"
    ranking = sorted(({"track_id": p["track_id"], "title": tracks[p["track_id"]]["title"],
                       "license": tracks[p["track_id"]]["license"]["code"],
                       "valence": p["valence"], "arousal": p["arousal"],
                       "distance": round(math.dist((p["valence"], p["arousal"]),
                                                   (a["target"]["valence"], a["target"]["arousal"])), 4)}
                      for p in preds if p["track_id"] not in excluded), key=lambda r: r["distance"])
    picks = [r["track_id"] for r in rec["recommendations"]]
    assert picks == [r["track_id"] for r in ranking[:5]], (picks, ranking[:5])

    saved = api.get(f"/api/projects/{project['project_id']}").json()["recommendation"]

    # 4. export the first pick; the bundled samples may be used with their credit (sent above), other images need the flag
    sample = image.resolve().parent == SAMPLES.resolve()
    if not (sample or args.confirm_image_rights):
        raise SystemExit("pass --confirm-image-rights to export a video of an image you have the right to use")
    t0 = time.perf_counter()
    top = rec["recommendations"][0]
    video_run = api.post("/api/agent", json={
        "message": f'I choose "{top["title"]}" (track_id {top["track_id"]}). Please create a 10-second video.',
        "project_id": project["project_id"], "image_rights_confirmed": True}).raise_for_status().json()
    export_s = time.perf_counter() - t0
    video = video_run["video"]
    attribution = api.get(video["attribution_url"]).text

    record = {
        "image": image.name, "use": args.use, "chat": f"{health['chat_provider']} ({run['model']})",
        "analysis": {"seconds": round(analysis_s, 1), "scene": a["scene_description"], "moods": words,
                     "target": a["target"], "source": a["target_source"]},
        "mood_anchors": {m["word"]: moods[m["word"]] for m in words},
        "eligible": len(ranking), "excluded": sorted(excluded), "ranking": ranking,
        "agent": {"seconds": round(agent_s, 1), "model": run["model"],
                  "trace": [{"tool": s["tool"], "args": s["args"], "ok": s["ok"], "start_ms": s["start_ms"], "ms": s["ms"]} for s in run["trace"]],
                  "picks": rec["recommendations"], "reply": run["reply"],
                  "citations": [c for ans in run["license_answers"] for c in ans["citations"]]},
        "saved": {k: saved[k] for k in ("summary", "track_ids", "highlighted", "license_evidence")},
        "export": {"seconds": round(export_s, 1), "trace": [s["tool"] for s in video_run["trace"]],
                   "video": {k: video[k] for k in ("title", "duration_s", "license", "credit_on_screen")},
                   "attribution": attribution},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "worked_example.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8",
                                              newline="\n")
    (OUT / "worked_example.md").write_text(markdown(record), encoding="utf-8", newline="\n")
    print("checks passed: target = weighted average of the anchors; exclusions follow the licence rules; "
          "picks = 5 nearest eligible tracks")
    print("wrote", OUT / "worked_example.md")


def markdown(r: dict) -> str:
    a, g = r["analysis"], r["agent"]
    sig = lambda x: f"{x:+.2f}"
    lines = [
        "# Worked example: one soundtrack request", "",
        f"Generated by `eval/worked_example.py` through the public API. Image: `{r['image']}` (a Studio sample), "
        f"intended use: {r['use']}, chat model: {r['chat']}. The script checks that the target is the weighted average "
        "of the mood anchors and that the agent's picks are the five eligible tracks nearest the target.", "",
        "## 1. Image → target emotion", "",
        f"Upload and image analysis: {a['seconds']} s. The chat model describes the image as: *{a['scene']}*", "",
        "| Mood word | Weight | Anchor valence | Anchor arousal |", "|---|---|---|---|",
    ]
    for m in a["moods"]:
        anchor = r["mood_anchors"][m["word"]]
        lines.append(f"| {m['word']} | {m['weight']:.2f} | {sig(anchor['valence'])} | {sig(anchor['arousal'])} |")
    w = " + ".join(f"{m['weight']:.2f}" for m in a["moods"])
    lines += ["", f"Target = weighted average of the anchors (weights sum {w}): valence **{sig(a['target']['valence'])}**, "
              f"arousal **{sig(a['target']['arousal'])}** (source: {a['source']}).", "",
              "## 2. Predictions and ranking", "",
              f"The prediction tool sends the {r['eligible']} tracks eligible for this use to `POST /api/predict` "
              f"(excluded by licence: {', '.join(r['excluded']) or 'none'}) and ranks them by Euclidean distance to "
              "the target. Top ten:", "",
              "| Rank | Track | Licence | Predicted valence | Predicted arousal | Distance |", "|---|---|---|---|---|---|"]
    for i, t in enumerate(r["ranking"][:10], 1):
        lines.append(f"| {i} | {t['title']} | {t['license']} | {sig(t['valence'])} | {sig(t['arousal'])} | "
                     f"{t['distance']:.3f}{' ← pick' if i <= 5 else ''} |")
    lines += ["", "## 3. Agent", "", f"One request, {g['seconds']} s, model {g['model']}. Tool calls, in the order they finished (licence lookups can run at the same time):", ""]
    for s in g["trace"]:
        args = ", ".join(f"{k}={v}" for k, v in s["args"].items() if k != "summary")
        lines.append(f"- `{s['tool']}` ({s['ms'] / 1000:.1f} s{', failed' if not s['ok'] else ''}): {args[:160]}")
    lines += ["", "What the tool returned for each pick (the reply is written from these):", "",
              "| Rank | Track | vs target | Tag conflict |", "|---|---|---|---|"]
    for p in g["picks"]:
        lines.append(f"| {p['rank']} | {p['title']} | {p['vs_target']} | {p.get('tag_conflict') or '—'} |")
    lines += ["", "Reply:", "", *[f"> {l}" if l else ">" for l in g["reply"].splitlines()], "", "Sources cited:", ""]
    lines += [f"- [{c['ref']}] {c['title']}, {c['section']}" for c in g["citations"]]
    s = r["saved"]
    lines += ["", "## 4. Saved record (MongoDB `projects`)", "",
              f"- track ids: {', '.join(s['track_ids'])}", f"- highlighted: {', '.join(s['highlighted'])}",
              f"- licence evidence: {', '.join(f'{k}: {v}' for k, v in s['license_evidence'].items())}",
              f"- summary: {s['summary']}", "",
              "## 5. Video export", "",
              f"A second request chooses the first pick: {r['export']['seconds']} s, tool calls: "
              f"{', '.join(r['export']['trace'])}. Video: {r['export']['video']['title']}, "
              f"{r['export']['video']['duration_s']:.0f} s, {r['export']['video']['license']}, on-screen credit: "
              f"{'yes' if r['export']['video']['credit_on_screen'] else 'no (this FFmpeg cannot draw text)'}.", "",
              "Attribution file:", "", "```", r["export"]["attribution"].rstrip(), "```", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
