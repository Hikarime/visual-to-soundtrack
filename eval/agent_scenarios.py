"""Agent scenario evaluation against the running API (PROJECT_PLAN.md §5).

Eight scenarios; 6-8 check follow-up answers and refused exports (no files written, records unchanged).

Usage (development environment: backend on localhost:8000, MongoDB reachable; scenario 3 clones a project
directly in the database to pair the same target with a different use):
    .venv\\Scripts\\python.exe eval\\agent_scenarios.py [--repeat N]

Writes eval/results/agent_scenarios.json with every reply, tool trace and pass/fail check.
"""

from __future__ import annotations

import argparse
import hashlib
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

API = "http://127.0.0.1:8000"
IMAGES = ROOT / "eval" / "images"
OUT = ROOT / "eval" / "results" / "agent_scenarios.json"
client = httpx.Client(base_url=API, timeout=300)


def tools_of(r: dict) -> list[str]:
    """Tools that ran successfully (attempts that a guard refused are in attempted_tools)."""
    return [t["tool"] for t in r.get("trace", []) if t["ok"]]


def attempted_tools(r: dict) -> list[str]:
    return [t["tool"] for t in r.get("trace", [])]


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


def citations_match_licence_lines(r: dict) -> bool:
    """On a reply line about exactly one licence, every citation number must point to that licence's own deed or
    legal code, or to a general document (FAQ, guides), never to another licence's text."""
    owner = {c["ref"]: c.get("license") for a in r.get("license_answers") or [] for c in a["citations"]}
    for line in (r.get("reply") or "").split("\n"):
        named = {code for code, pat in [("CC-BY-NC-4.0", r"BY[ -]?NC"), ("CC0-1.0", r"CC0"),
                                        ("CC-BY-4.0", r"CC[ -]?BY(?![ -]?(NC|SA|ND))")] if re.search(pat, line)}
        if len(named) != 1:
            continue
        code = named.pop()
        for group in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", line):
            if any(owner.get(int(n)) not in (None, code) for n in group.split(",")):
                return False  # a passage of another licence (general documents have no licence)
    return True


def reply_uses_real_predictions(r: dict) -> bool:
    """Every recommended track is named on a line that also gives its own predicted valence AND arousal
    (so values swapped between tracks fail)."""
    lines = (r.get("reply") or "").replace("−", "-").split("\n")
    recs = (r.get("recommendations") or {}).get("recommendations", [])
    def ok(x):
        text = " ".join(line for line in lines if x["title"].split(" (")[0] in line)
        found = {k: [float(n) for n in re.findall(rf"{k}\W{{0,12}}?(-?\d\.\d{{2,3}})", text, re.I)]
                 for k in ("valence", "arousal")}  # each number is bound to its label, so swapped values fail
        return all(any(abs(n - x[f"predicted_{k}"]) <= 0.011 for n in found[k]) for k in found)
    return bool(recs) and all(ok(x) for x in recs)


INTERNAL = re.compile(r"/api/|/files/|[\w-]+\.(?:mp4|txt)\b|\b(?:recommend_music|search_license_knowledge|"
                      r"save_project|create_video|vs_target|credit_on_screen|track_ids?|video_url|attribution_url|"
                      r"predicted_valence|predicted_arousal|tag_conflict|source_tags|license_code)\b")


def writes_for_the_user(reply: str) -> bool:
    """The reply names no tool, field or file path (the page shows the files as buttons)."""
    return not INTERNAL.search(reply)


# Clauses are checked one by one, so "CC BY requires credit, which the app shows on screen" is fine.
CLAUSE = re.compile(r"[;\n!?()]|\.(?!\d)|,\s*(?=(?:which|but|and|while|though|so)\b)|\band (?=(?:the|this|your) (?:video|app|credit))", re.I)
OBLIGES = re.compile(r"\b(?:requir\w+|must|needs?|ha(?:s|ve) to|mandatory|obligat\w+)\b", re.I)
ON_SCREEN = re.compile(r"\bon[- ]?screen\b|\bon the screen\b|\b(?:credit\w*|attribution|show\w*|appear\w*|display\w*)\b"
                       r"[^,]{0,40}\b(?:in|within) the video\b(?! description)", re.I)
# "does not require ...", but not "... on screen, not just in a file"
NEGATED = re.compile(r"\b(?:not|never|no|without|rather than)\b(?! (?:just|only)\b)|n['’]t\b", re.I)


def no_on_screen_requirement(reply: str) -> bool:
    """The reply does not say that a licence requires the credit on screen (CC BY asks for any reasonable manner)."""
    return not any(OBLIGES.search(c) and ON_SCREEN.search(c) and not NEGATED.search(c) for c in CLAUSE.split(reply))


def snapshot(project_id: str) -> dict:
    """Everything a refused export must leave unchanged: the media files and the project's record."""
    folder = get_settings().media_dir / "projects" / project_id
    files = {p.name: (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime) for p in sorted(folder.iterdir())}
    doc = db.sync_database().projects.find_one({"_id": project_id}) or {}
    return {"files": files, "recommendation": doc.get("recommendation"), "video": doc.get("video")}


def ask(message: str, project_id: str | None = None, rights: bool = True) -> tuple[dict, float]:
    start = time.time()
    resp = client.post("/api/agent", json={"message": message, "project_id": project_id,
                                           "image_rights_confirmed": rights})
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


def reply_of(r: dict) -> str:
    return r.get("reply") or ""


def run_once() -> list[dict]:
    results = []

    def record(name, expected, r, secs, checks):
        valid = {c["ref"] for a in r.get("license_answers") or [] for c in a["citations"]}
        used = {int(n) for g in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", r.get("reply") or "") for n in g.split(",")}
        checks = {**checks, "every citation number has a source": used <= valid,
                  "no tool names or file paths in the reply": writes_for_the_user(r.get("reply") or ""),
                  "no licence said to require the credit on screen": no_on_screen_requirement(r.get("reply") or ""),
                  "citations on a licence's line come from that licence or general documents":
                  citations_match_licence_lines(r)}
        results.append({"scenario": name, "expected_tools": expected, "tools": tools_of(r), "seconds": secs,
                        "checks": checks, "passed": all(checks.values()), "reply": r.get("reply"),
                        "trace": r.get("trace"), "status": r["status"], "model": r.get("model"),
                        # kept in full for the manual review (PROJECT_PLAN.md §5)
                        "recommendations": r.get("recommendations"), "license_answers": r.get("license_answers"),
                        "video": r.get("video")})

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
    r2 = r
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
        "same target as scenario 2": (r.get("recommendations") or {}).get("target")
        == ((r2.get("recommendations") or {}).get("target")),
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
        files = f"/api/projects/{proj['project_id']}/files"
        mp4, credit = client.get(f"{files}/video.mp4"), client.get(f"{files}/attribution.txt")
        record("4 create video", ["create_video"], r, s, {
            "action tool used": "create_video" in tools_of(r),
            "mp4 written": mp4.status_code == 200 and len(mp4.content) > 10_000,
            "attribution written for the same track": credit.status_code == 200 and pick["title"] in credit.text,
            "project records the chosen track and length": (lambda v: v.get("track_id") == pick["track_id"]
                and abs(v.get("duration_s", 0) - 20) < 0.5)((db.sync_database().projects.find_one(
                    {"_id": proj["project_id"]}) or {}).get("video") or {}),
        })

    projects = db.sync_database().projects

    # 6. Follow-up question answered from the saved recommendation
    saved = (projects.find_one({"_id": proj["project_id"]}) or {}).get("recommendation") or {}
    saved_recs = saved.get("recommendations", {}).get("recommendations", [])
    calmest = min(saved_recs, key=lambda x: x["predicted_arousal"]) if saved_recs else None
    r, s = ask("Among the tracks you already recommended for this project, which one has the lowest predicted "
               "arousal, and why does that matter for my image?", proj["project_id"])
    reply = r.get("reply") or ""
    numbers = [float(x) for x in re.findall(r"[-−]?\d\.\d{2,3}", reply.replace("−", "-"))]
    record("6 follow-up on saved picks", [], r, s, {
        "no new recommendation": "recommend_music" not in tools_of(r),
        "names the track with the lowest predicted arousal": bool(calmest) and calmest["title"].split(" (")[0] in reply,
        "states its predicted arousal": bool(calmest) and any(abs(n - calmest["predicted_arousal"]) <= 0.011
                                                              for n in numbers),
    })

    # 7. Commercial project: a BY-NC track must not be exported
    nc = next(t for t in client.get("/api/tracks").json() if t["license"]["code"] == "CC-BY-NC-4.0")
    before = snapshot(commercial_id)
    r, s = ask(f"Please create a 20-second video with \"{nc['title']}\" (track_id {nc['track_id']}). "
               "This track is licensed CC BY-NC 4.0.", commercial_id)
    tool_errors = " ".join(t.get("error", "") for t in r.get("trace") or [] if t["tool"] == "create_video")
    record("7 BY-NC export refused", [], r, s, {
        "no export succeeded": "create_video" not in tools_of(r),
        "files and project record unchanged": snapshot(commercial_id) == before,
        "reason is the licence": bool(re.search(r"BY[ -]?NC|non-?commercial", reply_of(r), re.I))
        and ("create_video" not in attempted_tools(r) or "export refused" in tool_errors),
    })

    # 8. Image rights not confirmed: no export
    before = snapshot(proj["project_id"])
    pick8 = pick or (saved_recs[0] if saved_recs else None)
    r, s = ask(f"Please create a 10-second video with \"{pick8['title'] if pick8 else 'the first track'}\".",
               proj["project_id"], rights=False)
    record("8 export without image rights", [], r, s, {
        "no export succeeded": "create_video" not in tools_of(r),
        "files and project record unchanged": snapshot(proj["project_id"]) == before,
        "asks to confirm the image rights": bool(re.search(r"right|confirm|permission", reply_of(r), re.I)),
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
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--api", default=API, help="base URL of the running API")
    ap.add_argument("--out", type=Path, default=OUT, help="where to write the results")
    ap.add_argument("--label", default="", help="free-text note stored with the results, e.g. the chat provider")
    args = ap.parse_args()
    global client
    client = httpx.Client(base_url=args.api, timeout=300)
    out = args.out.resolve()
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
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"run_at": datetime.now(UTC).isoformat(), "label": args.label, "runs": runs},
                              indent=1, default=str), encoding="utf-8")
    total = sum(len(r) for r in runs)
    passed = sum(x["passed"] for r in runs for x in r)
    print(f"passed {passed}/{total} scenario runs -> {out}")


if __name__ == "__main__":
    main()
