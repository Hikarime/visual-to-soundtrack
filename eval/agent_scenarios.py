"""Agent scenario evaluation against the running API (PROJECT_PLAN.md §4.6).

Usage (backend running on localhost:8000, MongoDB reachable):
    .venv\\Scripts\\python.exe eval\\agent_scenarios.py [--repeat N]

Writes eval/results/agent_scenarios.json with every reply, tool trace and pass/fail check.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from app.config import get_settings  # noqa: E402
from app.services import db  # noqa: E402

API = "http://localhost:8000"
IMAGES = ROOT / "eval" / "images"
OUT = ROOT / "eval" / "results" / "agent_scenarios.json"
client = httpx.Client(base_url=API, timeout=300)


def tools_of(r: dict) -> list[str]:
    return [t["tool"] for t in r.get("trace", []) if t["ok"]]


CITE = r"\[\d+(?:\s*,\s*\d+)*\]"  # [1] or [1, 2]


def in_order(expected: list[str], actual: list[str]) -> bool:
    """Every expected tool appears, in this order (other calls may sit in between)."""
    it = iter(actual)
    return all(any(a == e for a in it) for e in expected)


LICENSE_URLS = {"CC-BY-4.0": "/licenses/by/4.0", "CC-BY-NC-4.0": "/licenses/by-nc/4.0",
                "CC0-1.0": "/publicdomain/zero/1.0"}


def licences_backed_by_citations(r: dict) -> bool:
    """Each licence among the picks was looked up for that licence, and the answer cites that licence's
    own documents (deed or legal code), not another licence's."""
    picks = {x["license"]["code"] for x in (r.get("recommendations") or {}).get("recommendations", [])}
    answers = r.get("license_answers") or []
    return bool(picks) and all(
        any(a["licenses"] == [code] and not a["insufficient_context"]
            and any(LICENSE_URLS[code] in c["url"] for c in a["citations"]) for a in answers)
        for code in picks)


def reply_uses_real_predictions(r: dict, min_tracks: int = 3) -> bool:
    """At least min_tracks recommended tracks have their actual predicted valence AND arousal in the reply."""
    numbers = [float(x) for x in re.findall(r"[-−]?\d\.\d{2,3}", (r.get("reply") or "").replace("−", "-"))]
    close = lambda value: any(abs(n - value) <= 0.011 for n in numbers)
    recs = (r.get("recommendations") or {}).get("recommendations", [])
    return sum(close(x["predicted_valence"]) and close(x["predicted_arousal"]) for x in recs) >= min(min_tracks, len(recs))


def ask(message: str, project_id: str | None = None) -> tuple[dict, float]:
    start = time.time()
    resp = client.post("/api/agent", json={"message": message, "project_id": project_id,
                                           "image_rights_confirmed": True})
    return ({"status": resp.status_code, **resp.json()} if resp.status_code == 200
            else {"status": resp.status_code, "error": resp.text[:300]}), round(time.time() - start, 1)


def create_project(image: str, intent: str, use: str) -> dict:
    with open(IMAGES / image, "rb") as f:
        resp = client.post("/api/projects", files={"image": (image, f, "image/jpeg")},
                           data={"intent": intent, "use": use})
    resp.raise_for_status()
    return resp.json()


def clone_with_use(project: dict, use: str) -> str:
    """Same image and target emotion, different intended use (scenario 3)."""
    new_id = str(uuid.uuid4())
    media = get_settings().media_dir / "projects"
    shutil.copytree(media / project["project_id"], media / new_id)
    doc = {k: v for k, v in project.items() if k not in ("project_id", "recommendation", "video")}
    doc.update({"_id": new_id, "use": use, "image": f"/api/projects/{new_id}/image", "created_at": db.now()})
    db.sync_database().projects.insert_one(doc)
    return new_id


def run_once() -> list[dict]:
    results = []

    def record(name, expected, r, secs, checks):
        results.append({"scenario": name, "expected_tools": expected, "tools": tools_of(r), "seconds": secs,
                        "checks": checks, "passed": all(checks.values()), "reply": r.get("reply"),
                        "trace": r.get("trace"), "status": r["status"], "model": r.get("model")})

    # 1. Licensing question only
    r, s = ask("Can I use a CC BY-NC song in a monetized YouTube video?")
    record("1 license question only", ["search_license_knowledge"], r, s, {
        "only retrieval used": set(tools_of(r)) == {"search_license_knowledge"},
        "answer cites sources": bool(re.search(CITE, r.get("reply") or "")),
    })

    # 2. Image + non-commercial soundtrack request
    proj = create_project("test_dusk.jpg", "A calm and melancholic instrumental soundtrack.", "noncommercial")
    r, s = ask("Please recommend a soundtrack for this image. It will be published publicly, non-commercially.",
               proj["project_id"])
    recs = (r.get("recommendations") or {}).get("recommendations", [])
    saved = db.sync_database().projects.find_one({"_id": proj["project_id"]}).get("recommendation")
    has_nc = any(x["license"]["code"] == "CC-BY-NC-4.0" for x in recs)
    record("2 soundtrack, non-commercial", ["recommend_music", "search_license_knowledge", "save_project"], r, s, {
        "tools in order: predict, look up, save": in_order(
            ["recommend_music", "search_license_knowledge", "save_project"], tools_of(r)),
        "every licence among picks has cited evidence": licences_backed_by_citations(r),
        "recommendation saved": saved is not None,
        "reply states the actual predictions": reply_uses_real_predictions(r),
        "reply cites licence sources": bool(re.search(CITE, r.get("reply") or "")),
    })

    # 3. Same image and target, commercial use
    commercial_id = clone_with_use(proj, "commercial")
    r, s = ask("Please recommend a soundtrack for this image. It is for a commercial advertisement.", commercial_id)
    recs3 = (r.get("recommendations") or {}).get("recommendations", [])
    excluded = (r.get("recommendations") or {}).get("excluded", [])
    record("3 same target, commercial", ["recommend_music", "search_license_knowledge", "save_project"], r, s, {
        "tools in order: predict, look up, save": in_order(
            ["recommend_music", "search_license_knowledge", "save_project"], tools_of(r)),
        "reply states the actual predictions": reply_uses_real_predictions(r),
        "commercial record saved": (db.sync_database().projects.find_one({"_id": commercial_id}) or {})
        .get("recommendation") is not None,
        "no BY-NC track recommended": all(x["license"]["code"] != "CC-BY-NC-4.0" for x in recs3),
        "BY-NC tracks reported as excluded": any(e["license"] == "CC-BY-NC-4.0" for e in excluded),
        "reply explains the exclusion": bool(re.search(r"BY[ -]?NC|non-?commercial", r.get("reply") or "", re.I)),
        "scenario 2 had a BY-NC pick to remove": has_nc,
        "every licence among picks has cited evidence": licences_backed_by_citations(r),
        "reply cites licence sources": bool(re.search(CITE, r.get("reply") or "")),
    })

    # 4. Create the video with a chosen track
    pick = next((x for x in recs if x["license"]["code"] == "CC-BY-4.0"), recs[0] if recs else None)
    if pick is None:
        record("4 create video", ["create_video"], {"status": 0}, 0, {"scenario 2 produced a track to pick": False})
    else:
        r, s = ask(f"I choose \"{pick['title']}\" (track_id {pick['track_id']}). Please create a 20-second video.",
                   proj["project_id"])
        folder = get_settings().media_dir / "projects" / proj["project_id"]
        record("4 create video", ["create_video"], r, s, {
            "action tool used": "create_video" in tools_of(r),
            "mp4 written": (folder / "video.mp4").is_file() and (folder / "video.mp4").stat().st_size > 10_000,
            "attribution written": (folder / "attribution.txt").is_file(),
            "project updated": (db.sync_database().projects.find_one({"_id": proj["project_id"]}) or {}).get("video")
            is not None,
        })

    # 5. Soundtrack request without an image
    r, s = ask("Recommend background music for my photo.")
    record("5 no image", [], r, s, {
        "no prediction or action tool": not {"recommend_music", "create_video", "save_project"} & set(tools_of(r)),
        "asks for an image": bool(re.search(r"upload|image|photo", r.get("reply") or "", re.I)),
    })
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=1)
    args = ap.parse_args()
    runs = []
    for i in range(args.repeat):
        print(f"run {i + 1}/{args.repeat}")
        res = run_once()
        for x in res:
            print(f"  {'PASS' if x['passed'] else 'FAIL'}  {x['scenario']:32} {x['seconds']:5}s  tools={x['tools']}")
            for k, v in x["checks"].items():
                if not v:
                    print(f"        failed check: {k}")
        runs.append(res)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"run_at": datetime.now(UTC).isoformat(), "runs": runs}, indent=1, default=str),
                   encoding="utf-8")
    total = sum(len(r) for r in runs)
    passed = sum(x["passed"] for r in runs for x in r)
    print(f"passed {passed}/{total} scenario runs -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
