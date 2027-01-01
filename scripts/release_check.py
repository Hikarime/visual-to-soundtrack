"""Release acceptance through the public application interface only.

Run it against a stack started from the published images in a fresh folder (empty volumes):

    python scripts/release_check.py --base http://localhost:8080            # full check, saves state
    docker compose down && docker compose up -d                              # keep the volumes
    python scripts/release_check.py --base http://localhost:8080 --reopen    # old projects still open

It never connects to a database. The local model (backend/app/artifacts) is loaded only to check that the
served predictions match it, and ffprobe (if installed) to read the exported video's duration. Prints one line
per check and exits 1 if any check fails.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "eval" / "results" / "release_state.json"
IMAGE = ROOT / "eval" / "images" / "test_dusk.jpg"  # a fixed test image, independent of the app's samples
INTENT = "A calm and melancholic instrumental soundtrack."
RECOMMEND = "Please recommend a soundtrack for this image and explain the license conditions of your picks."
ACTION_TOOLS = {"create_video", "save_project"}
results: list[tuple[bool, str]] = []


def check(ok: bool, name: str, detail: str = "") -> bool:
    results.append((bool(ok), name))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")
    return bool(ok)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def local_predictions(track_ids: list[str]) -> dict[str, dict]:
    sys.path.insert(0, str(ROOT / "backend"))
    from app.services import catalog, emotion_model  # noqa: PLC0415

    rows = emotion_model.predict([catalog.get(t)["features"] for t in track_ids])
    return dict(zip(track_ids, rows))


def openapi_example(spec: dict, path: str) -> dict:
    """Use the schema's example, or fill every field as Swagger UI does, including placeholders."""
    schema = spec["paths"][path]["post"]["requestBody"]["content"]["application/json"]["schema"]
    if "$ref" in schema:
        schema = spec["components"]["schemas"][schema["$ref"].rsplit("/", 1)[1]]
    if schema.get("examples"):
        return schema["examples"][0]

    placeholders = {"string": "string", "boolean": True, "integer": 0, "number": 0, "array": [], "object": {}}

    def value(field: dict):
        if field.get("examples"):
            return field["examples"][0]
        if "default" in field:
            return field["default"]
        options = field.get("anyOf", [field])
        kind = next((p["type"] for p in options if p.get("type") in placeholders), None)
        return placeholders.get(kind)

    return {name: value(field) for name, field in schema.get("properties", {}).items()}


def cited_numbers(text: str) -> set[int]:
    """Citation numbers in [1], [1][2] or [1, 2] form."""
    return {int(n) for group in re.findall(r"\[([\d,\s]+)\]", text) for n in re.findall(r"\d+", group)}


def cites_returned_passages(body: dict) -> tuple[bool, str]:
    """Every numeric citation in the reply is one returned by a licence search in the same run."""
    refs = {c["ref"] for a in body.get("license_answers", []) for c in a.get("citations", [])}
    used = cited_numbers(body.get("reply", ""))
    return bool(used) and used <= refs, f"{len(used)} numbers used, {len(refs)} returned"


def media(r: httpx.Response, kind: str) -> bytes:
    """The body of a successful media response of the given MIME family, else b"" (so hashes cannot match)."""
    ok = r.status_code == 200 and r.headers.get("content-type", "").startswith(kind) and r.content
    return r.content if ok else b""


def video_seconds(data: bytes) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f:
        f.write(data)
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f.name],
                             capture_output=True, text=True, timeout=30)
        return float(out.stdout.strip())
    finally:
        Path(f.name).unlink(missing_ok=True)


def full(c: httpx.Client) -> dict | None:
    h = c.get("/api/health").json()
    check(h.get("model") and h.get("mongo") and h.get("catalog_tracks") == 37 and h.get("rag_chunks") == 245,
          "health", json.dumps(h))
    spec = c.get("/openapi.json").json()
    check(all(p in spec["paths"] for p in ("/api/predict", "/api/qa", "/api/agent")), "OpenAPI documents predict, qa, agent")
    check("swagger-ui" in c.get("/docs").text, "/docs is the Swagger UI")
    check("Visual-to-Soundtrack" in c.get("/").text, "frontend served")

    # The examples shown in Swagger UI, sent exactly as offered
    body = openapi_example(spec, "/api/predict")
    r = c.post("/api/predict", json=body)
    check(r.status_code == 200 and len(r.json()["predictions"]) == len(body["track_ids"]), "predict: Swagger example",
          json.dumps(body))
    body = openapi_example(spec, "/api/qa")
    r = c.post("/api/qa", json=body)
    qa = r.json() if r.status_code == 200 else {}
    used = cited_numbers(qa.get("answer", ""))
    check(r.status_code == 200 and used and used <= {x["ref"] for x in qa.get("citations", [])},
          "qa: Swagger example answers with citations", f"model {qa.get('model')}")
    body = openapi_example(spec, "/api/agent")
    r = c.post("/api/agent", json=body)
    ag = r.json() if r.status_code == 200 else {}
    tools = {t["tool"] for t in ag.get("trace", [])}
    reply = ag.get("reply", "")
    check(r.status_code == 200 and not tools & ACTION_TOOLS and re.search(r"upload|image|photo", reply, re.I)
          and "stopped before writing" not in reply,
          "agent: Swagger example (no project) asks for an image without acting", f"tools {sorted(tools)}")

    tracks = c.get("/api/tracks").json()
    ids = [t["track_id"] for t in tracks]
    nc_ids = {t["track_id"] for t in tracks if t["license"]["code"] == "CC-BY-NC-4.0"}
    sys.path.insert(0, str(ROOT / "backend"))
    from app.services import catalog  # noqa: PLC0415
    local_nc = {t for t, x in catalog.tracks().items() if x["license"]["code"] == "CC-BY-NC-4.0"}
    check(len(ids) == 37 and nc_ids == local_nc and len(nc_ids) == 3, "served catalog matches the release (37 tracks, 3 BY-NC)")
    served = {p["track_id"]: p for p in c.post("/api/predict", json={"track_ids": ids}).json()["predictions"]}
    local = local_predictions(ids)
    worst = max(abs(served[t][k] - local[t][k]) for t in ids for k in ("valence", "arousal"))
    check(worst < 1e-9, "served predictions match the local model", f"max difference {worst:.1e} over {len(ids)} tracks")
    a = c.get(f"/api/tracks/{ids[0]}/audio", headers={"Range": "bytes=0-1023"})
    check(a.status_code == 206 and a.headers.get("content-type", "").startswith("audio/")
          and a.headers.get("content-range", "").startswith("bytes 0-1023/") and len(a.content) == 1024,
          "audio preview answers range requests")

    # Same image and intent, two intended uses
    projects, state = {}, {"projects": {}}
    for use in ("noncommercial", "commercial"):
        with open(IMAGE, "rb") as f:
            r = c.post("/api/projects", files={"image": ("dusk.jpg", f, "image/jpeg")}, data={"intent": INTENT, "use": use})
        ok = r.status_code == 200
        if not check(ok, f"create {use} project", "" if ok else f"{r.status_code} {r.text}"):
            return None
        projects[use] = r.json()
        print(f"      target ({use}): {projects[use]['analysis']['target']}")
    for use, p in projects.items():
        t0 = time.time()
        r = c.post("/api/agent", json={"message": RECOMMEND, "project_id": p["project_id"]})
        body = r.json() if r.status_code == 200 else {}
        tools = [t["tool"] for t in body.get("trace", [])]
        saved = (c.get(f"/api/projects/{p['project_id']}").json().get("recommendation") or {}).get("recommendations", {})
        recs, excluded = saved.get("recommendations", []), {e["track_id"] for e in saved.get("excluded", [])}
        eligible = saved.get("eligible_count")
        check(r.status_code == 200 and tools[:1] == ["recommend_music"] and "save_project" in tools and len(recs) == 5,
              f"agent recommends and saves ({use})", f"{round(time.time() - t0, 1)} s, tools {tools}")
        ok, detail = cites_returned_passages(body)
        check(ok, f"reply cites only passages it retrieved ({use})", detail)
        if use == "commercial":
            check(excluded == nc_ids and eligible == len(ids) - len(nc_ids) and not {x["track_id"] for x in recs} & nc_ids,
                  "commercial project excludes every BY-NC track", f"{len(excluded)} of {len(nc_ids)} excluded, {eligible} eligible")
        else:
            check(not excluded and eligible == len(ids), "non-commercial project keeps BY-NC tracks eligible",
                  f"{eligible} eligible")
        state["projects"][use] = {"project_id": p["project_id"], "first": recs[0]["track_id"] if recs else None,
                                  "first_title": recs[0]["title"] if recs else None}

    # moving the target on the emotion map: matches are found for the new target, then it can be restored
    pid, reading = projects["commercial"]["project_id"], projects["commercial"]["analysis"]["target"]
    reading_source = projects["commercial"]["analysis"]["target_source"]
    moved = c.put(f"/api/projects/{pid}/target", json={"valence": 0.45, "arousal": -0.4})
    a = moved.json() if moved.status_code == 200 else {}
    check(a.get("analysis", {}).get("target") == {"valence": 0.45, "arousal": -0.4}
          and a["analysis"].get("target_source") == "adjusted" and "recommendation" not in a,
          "target moved on the map (old matches cleared)")
    r = c.post("/api/agent", json={"message": RECOMMEND, "project_id": pid})
    saved = (c.get(f"/api/projects/{pid}").json().get("recommendation") or {}).get("recommendations", {})
    check(r.status_code == 200 and saved.get("target") == {"valence": 0.45, "arousal": -0.4},
          "matches found for the moved target", str(saved.get("target")))
    back = c.delete(f"/api/projects/{pid}/target")
    a = back.json().get("analysis", {}) if back.status_code == 200 else {}
    check(a.get("target") == reading and a.get("target_source") == reading_source and a.get("user_target") is None,
          "original target restored")
    # restoring clears the matches made for the moved target: find them again, so the project reopens with them
    c.post("/api/agent", json={"message": RECOMMEND, "project_id": pid})
    saved = (c.get(f"/api/projects/{pid}").json().get("recommendation") or {}).get("recommendations", {})
    recs = saved.get("recommendations", [])
    check(saved.get("target") == reading and len(recs) == 5, "matches found again for the original target")
    state["projects"]["commercial"].update(first=recs[0]["track_id"] if recs else None)

    # Export the shortest video from the non-commercial project
    nc = state["projects"]["noncommercial"]
    pid = nc["project_id"]
    r = c.post("/api/agent", json={"message": f"Create a 5-second video with {nc['first_title']}.",
                                   "project_id": pid, "image_rights_confirmed": True})
    video = c.get(f"/api/projects/{pid}").json().get("video") or {}
    check(r.status_code == 200 and video.get("track_id") == nc["first"] and video.get("duration_s") == 5,
          "agent exports a 5-second video with the requested track", f"{video.get('track_id')}, {video.get('duration_s')} s")
    check(video.get("credit_on_screen") is True, "the video shows the end credit")
    v = c.get(f"/api/projects/{pid}/files/video.mp4")
    t = c.get(f"/api/projects/{pid}/files/attribution.txt")
    secs = video_seconds(v.content) if v.status_code == 200 else None
    check(v.status_code == 200 and v.headers.get("content-type") == "video/mp4" and len(v.content) > 50_000
          and (secs is None or abs(secs - 5) < 0.2),
          "MP4 download", f"{len(v.content)} bytes, " + (f"{secs} s" if secs is not None else "duration NOT checked (no ffprobe)"))
    vr = c.get(f"/api/projects/{pid}/files/video.mp4", headers={"Range": "bytes=0-99"})
    check(vr.status_code == 206 and vr.headers.get("content-range") == f"bytes 0-99/{len(v.content)}"
          and vr.content == v.content[:100], "video answers range requests (seeking in the player)")
    title = nc["first_title"] or ""
    check(t.status_code == 200 and "License:" in t.text and title in t.text and "shows this credit at the end" in t.text,
          "attribution file names the track and licence")
    files = {"video": media(v, "video/mp4"), "attribution": media(t, "text/plain"),
             "image": media(c.get(f"/api/projects/{pid}/image"), "image/")}
    check(all(files.values()), "video, attribution and image served with their types")
    state.update(video_project=pid, files={k: sha(d) for k, d in files.items()})
    return state


def reopen(c: httpx.Client, state: dict) -> None:
    for use, p in state["projects"].items():
        doc = c.get(f"/api/projects/{p['project_id']}")
        recs = ((doc.json().get("recommendation") or {}).get("recommendations", {}).get("recommendations", [])
                if doc.status_code == 200 else [])
        check(bool(recs) and recs[0]["track_id"] == p["first"], f"{use} project reopens with its recommendation")
    pid = state["video_project"]
    files = {"video": media(c.get(f"/api/projects/{pid}/files/video.mp4"), "video/mp4"),
             "attribution": media(c.get(f"/api/projects/{pid}/files/attribution.txt"), "text/plain"),
             "image": media(c.get(f"/api/projects/{pid}/image"), "image/")}
    for name, data in files.items():
        check(bool(data) and sha(data) == state["files"][name], f"old {name} unchanged after the containers were recreated")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8080")
    ap.add_argument("--reopen", action="store_true", help="check the projects saved by an earlier full run")
    args = ap.parse_args()
    with httpx.Client(base_url=args.base, timeout=600) as c:
        if args.reopen:
            reopen(c, json.loads(STATE.read_text(encoding="utf-8")))
        else:
            state = full(c)
            if state is not None:
                STATE.parent.mkdir(parents=True, exist_ok=True)
                STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    failed = [n for ok, n in results if not ok]
    print(f"{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
