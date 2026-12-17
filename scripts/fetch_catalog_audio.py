"""Download the catalog audio (needed to build the backend image from source).

The MP3s are not in the repository. This script downloads each track listed in catalog/sources.json into
catalog/audio/ and checks it against the SHA-256 stored in catalog/catalog.json, so the audio matches the
features the app was built with. Standard library only.

    python scripts/fetch_catalog_audio.py
"""

from __future__ import annotations

import hashlib
import http.client
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "catalog" / "audio"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    sources = {s["track_id"]: s for s in
               json.loads((ROOT / "catalog" / "sources.json").read_text(encoding="utf-8"))["tracks"]}
    tracks = json.loads((ROOT / "catalog" / "catalog.json").read_text(encoding="utf-8"))["tracks"]
    AUDIO.mkdir(parents=True, exist_ok=True)
    failed = []
    for t in tracks:
        path = AUDIO / t["audio_file"]
        if path.exists() and sha256(path) == t["audio_sha256"]:
            continue
        print(f"downloading {t['track_id']}")
        req = urllib.request.Request(sources[t["track_id"]]["download_url"],
                                     headers={"User-Agent": "Mozilla/5.0 (catalog fetch)"})
        tmp = path.with_suffix(".part")
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
                f.write(r.read())
            if sha256(tmp) != t["audio_sha256"]:
                failed.append(t["track_id"])
                print(f"  checksum mismatch for {t['track_id']}: the source file has changed", file=sys.stderr)
                continue
            tmp.replace(path)
        except (OSError, http.client.HTTPException) as e:  # network errors and truncated responses
            failed.append(t["track_id"])
            print(f"  download failed for {t['track_id']}: {e}", file=sys.stderr)
        finally:
            tmp.unlink(missing_ok=True)
    print(f"{len(tracks) - len(failed)}/{len(tracks)} tracks present and verified")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
