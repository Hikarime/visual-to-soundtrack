"""Shared acoustic feature extraction for Visual-to-Soundtrack.

The same functions are used for DEAM training clips and for catalog tracks, so
training and inference features are computed identically:

    audio file --ffmpeg--> mono 16 kHz float32 --opensmile--> 88 eGeMAPSv02 functionals
    audio file --ffmpeg--> mono 24 kHz float32 --MERT-v1-95M--> layer 7, averaged over time: 768 values

The model uses both sets together (MODEL_FEATURE_NAMES). The MERT part is computed offline by
ml/extract_mert_features.py (it needs torch); the app only reads stored values.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
import opensmile
import pandas as pd

SAMPLE_RATE = 16_000
SEGMENT_SECONDS = 45.0

_smile = opensmile.Smile(
    feature_set=opensmile.FeatureSet.eGeMAPSv02,
    feature_level=opensmile.FeatureLevel.Functionals,
)
FEATURE_NAMES: list[str] = list(_smile.feature_names)

MERT_LAYER = 7  # chosen by cross-validation on the DEAM development set (notebook B.2)
MERT_FEATURE_NAMES: list[str] = [f"mert_l{MERT_LAYER}_{i:03d}" for i in range(768)]
MODEL_FEATURE_NAMES: list[str] = FEATURE_NAMES + MERT_FEATURE_NAMES


def catalog_segment_start(duration_s: float) -> float:
    """Start of the fixed 45 s excerpt used for a catalog track."""
    return 30.0 if duration_s >= 90.0 else 0.0


def decode_audio(path: str | Path, start: float = 0.0, duration: float | None = None,
                 sample_rate: int = SAMPLE_RATE) -> np.ndarray:
    """Decode (part of) an audio file to mono float32 at `sample_rate` (default SAMPLE_RATE) using ffmpeg."""
    cmd = ["ffmpeg", "-loglevel", "error", "-nostdin"]
    if start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(path)]
    if duration is not None:
        cmd += ["-t", f"{duration:.3f}"]
    cmd += ["-ac", "1", "-ar", str(sample_rate), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    signal = np.frombuffer(raw, dtype=np.float32)
    if signal.size == 0:
        raise ValueError(f"No audio decoded from {path}")
    return signal


def extract_features(path: str | Path, start: float = 0.0, duration: float | None = None) -> pd.Series:
    """Return the 88 eGeMAPSv02 functionals for the given audio segment."""
    signal = decode_audio(path, start, duration)
    feats = _smile.process_signal(signal, SAMPLE_RATE)
    return feats.iloc[0][FEATURE_NAMES].astype(float)
