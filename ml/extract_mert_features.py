"""Extract MERT-v1-95M representations for DEAM clips or catalog excerpts (offline only).

MERT is a self-supervised music model (m-a-p/MERT-v1-95M, CC BY-NC 4.0 weights). Each 45-second
clip is decoded with the same ffmpeg routine as the eGeMAPS features (mono, here at MERT's 24 kHz),
passed through the model once, and every transformer layer's output is averaged over time, giving
a (13, 768) array per clip: the input embedding plus 12 layers. Which layer(s) to use is chosen
later by cross-validation on the development set.

Usage:
    .venv\\Scripts\\python.exe ml\\extract_mert_features.py deam <deam_raw_dir> <out_dir>
    .venv\\Scripts\\python.exe ml\\extract_mert_features.py catalog <out_dir>

One .npy file per clip is written to <out_dir>; existing files are skipped, so the script can be
re-run after an interruption. Needs `torch` and `transformers` (not part of the app runtime).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import AutoModel, Wav2Vec2FeatureExtractor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vts_features import SEGMENT_SECONDS, decode_audio  # noqa: E402

MODEL_ID = "m-a-p/MERT-v1-95M"
REVISION = "12af15fef9d0ac838c3f475bfbbf26d2060dd4f5"  # pinned: the model code is downloaded from this commit
ROOT = Path(__file__).resolve().parents[1]
LABELS = "annotations/annotations/annotations averaged per song/song_level/static_annotations_averaged_songs_1_2000.csv"


class Mert:
    def __init__(self) -> None:
        self.device = "cuda" if torch.cuda.is_available() else "cpu"  # a GPU only makes extraction faster
        self.model = AutoModel.from_pretrained(MODEL_ID, revision=REVISION, trust_remote_code=True).eval().to(self.device)
        self.proc = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_ID, revision=REVISION, trust_remote_code=True)
        self.sample_rate = self.proc.sampling_rate
        # Collect each layer's output with hooks (works whether or not the encoder returns hidden states).
        self._outputs: list[torch.Tensor] = []
        self.model.feature_projection.register_forward_hook(lambda m, i, o: self._outputs.append(o))
        for layer in self.model.encoder.layers:
            layer.register_forward_hook(lambda m, i, o: self._outputs.append(o[0] if isinstance(o, tuple) else o))

    @torch.no_grad()
    def embed(self, path: Path, start: float = 0.0, duration: float | None = None) -> np.ndarray:
        signal = decode_audio(path, start, duration, sample_rate=self.sample_rate)
        inputs = self.proc(signal, sampling_rate=self.sample_rate, return_tensors="pt").to(self.device)
        self._outputs.clear()
        self.model(**inputs)
        layers = [o[0].mean(dim=0) for o in self._outputs]  # each: (frames, 768) -> (768,)
        return torch.stack(layers).float().cpu().numpy().astype(np.float32)  # (13, 768)


def run(items: list[tuple[str, Path, float, float | None]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    todo = [it for it in items if not (out_dir / f"{it[0]}.npy").exists()]
    print(f"clips: {len(items)}, already done: {len(items) - len(todo)}, to do: {len(todo)}", flush=True)
    if not todo:
        return
    mert = Mert()
    print(f"device: {mert.device}", flush=True)
    start_time = time.time()
    for i, (key, path, start, duration) in enumerate(todo, 1):
        try:
            np.save(out_dir / f"{key}.npy", mert.embed(path, start, duration))
        except Exception as e:  # keep going; report at the end of the line
            print(f"  failed {key}: {type(e).__name__}: {e}", flush=True)
        if i % 50 == 0 or i == len(todo):
            rate = (time.time() - start_time) / i
            print(f"  {i}/{len(todo)}  {rate:.2f} s/clip  ~{rate * (len(todo) - i) / 60:.0f} min left", flush=True)


def main() -> None:
    torch.set_num_threads(max(1, torch.get_num_threads()))
    if sys.argv[1] == "deam":
        raw_dir, out_dir = Path(sys.argv[2]), Path(sys.argv[3])
        wanted = set(pd.read_csv(raw_dir / LABELS, skipinitialspace=True)["song_id"].astype(int))
        audio = {int(p.stem): p for p in raw_dir.rglob("*.mp3") if p.stem.isdigit() and int(p.stem) in wanted}
        run([(str(sid), audio[sid], 0.0, None) for sid in sorted(audio)], out_dir)
    elif sys.argv[1] == "catalog":
        out_dir = Path(sys.argv[2])
        catalog = json.loads((ROOT / "catalog/catalog.json").read_text(encoding="utf-8"))
        tracks = catalog["tracks"] if isinstance(catalog, dict) else catalog
        run([(t["track_id"], ROOT / "catalog/audio" / t["audio_file"], t["segment_start_s"], SEGMENT_SECONDS)
             for t in tracks], out_dir)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
