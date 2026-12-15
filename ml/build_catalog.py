"""Build catalog/catalog.json from catalog/sources.json.

For each track: download the MP3 (if not already present), read its duration,
choose the fixed 45-second excerpt and extract the same 88 eGeMAPSv02 features
used for training (ml/vts_features.py).

Usage:
    .venv\\Scripts\\python.exe ml\\build_catalog.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ml"))
from vts_features import SEGMENT_SECONDS, catalog_segment_start, extract_features  # noqa: E402

SOURCES = ROOT / "catalog" / "sources.json"
AUDIO = ROOT / "catalog" / "audio"
OUT = ROOT / "catalog" / "catalog.json"


def duration_seconds(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout
    return float(out.strip())


def download(url: str, path: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (catalog builder)"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())


def main() -> None:
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    AUDIO.mkdir(parents=True, exist_ok=True)
    out = []
    for s in sources["tracks"]:
        audio = AUDIO / f"{s['track_id']}.mp3"
        if not audio.exists():
            print("downloading", s["track_id"])
            download(s["download_url"], audio)
        dur = duration_seconds(audio)
        if dur < SEGMENT_SECONDS:
            print(f"skip {s['track_id']}: {dur:.0f}s is shorter than {SEGMENT_SECONDS:.0f}s")
            continue
        start = catalog_segment_start(dur)
        feats = extract_features(audio, start, SEGMENT_SECONDS)
        out.append({
            **{k: v for k, v in s.items() if k != "download_url"},
            "duration_s": round(dur, 1),
            "segment_start_s": start,
            "segment_seconds": SEGMENT_SECONDS,
            "audio_file": audio.name,
            "features": {k: float(v) for k, v in feats.items()},
        })
        print(f"{s['track_id']:38} {dur:6.0f}s  excerpt {start:.0f}-{start + SEGMENT_SECONDS:.0f}s")
    OUT.write_text(json.dumps({"verified_on": sources["verified_on"], "tracks": out}, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} with {len(out)} tracks")


if __name__ == "__main__":
    main()
