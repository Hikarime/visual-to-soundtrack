"""Extract eGeMAPSv02 features for every DEAM clip that has a static label.

Usage:
    .venv\\Scripts\\python.exe ml\\extract_deam_features.py <deam_raw_dir> <output_csv>

<deam_raw_dir> contains the extracted DEAM audio (any sub-folder) and the
annotations folder. Each 45-second clip is processed whole. Output: one row per
song_id with 88 feature columns. Already-processed song_ids are skipped, so the
script can be re-run after an interruption.
"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vts_features import FEATURE_NAMES, extract_features  # noqa: E402

LABELS = "annotations/annotations/annotations averaged per song/song_level/static_annotations_averaged_songs_1_2000.csv"


def _one(song_id: int, path: str) -> tuple[int, list[float] | None, str]:
    try:
        return song_id, extract_features(path).tolist(), ""
    except Exception as e:  # keep going; failures are reported at the end
        return song_id, None, f"{type(e).__name__}: {e}"


def main(raw_dir: Path, out_csv: Path) -> None:
    labels = pd.read_csv(raw_dir / LABELS, skipinitialspace=True)
    wanted = set(labels["song_id"].astype(int))
    audio = {int(p.stem): p for p in raw_dir.rglob("*.mp3") if p.stem.isdigit() and int(p.stem) in wanted}
    print(f"labelled clips: {len(wanted)}, audio files found: {len(audio)}")

    done = set()
    if out_csv.exists():
        # Keep only complete, valid rows from an earlier run and rewrite the file, so an interrupted
        # last line is dropped instead of being treated as finished.
        prev = pd.read_csv(out_csv, on_bad_lines="skip")
        if list(prev.columns) != ["song_id", *FEATURE_NAMES]:
            sys.exit(f"{out_csv} has a different feature header; delete it and re-run.")
        prev = prev.dropna()
        prev.to_csv(out_csv, index=False)
        done = set(prev["song_id"].astype(int))
    todo = sorted(set(audio) - done)
    print(f"already extracted: {len(done)}, to do: {len(todo)}")

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    write_header = not out_csv.exists()
    failures = []
    with ProcessPoolExecutor() as pool, open(out_csv, "a", encoding="utf-8", newline="") as f:
        if write_header:
            f.write(",".join(["song_id", *FEATURE_NAMES]) + "\n")
        futures = [pool.submit(_one, sid, str(audio[sid])) for sid in todo]
        for i, fut in enumerate(as_completed(futures), 1):
            sid, values, err = fut.result()
            if values is None:
                failures.append((sid, err))
            else:
                f.write(",".join([str(sid), *(repr(v) for v in values)]) + "\n")
            if i % 100 == 0:
                f.flush()
                print(f"  {i}/{len(todo)}")

    missing_audio = sorted(wanted - set(audio))
    print(f"done. failures: {len(failures)}, labelled clips without audio: {len(missing_audio)}")
    for sid, err in failures[:10]:
        print("  failed", sid, err)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
