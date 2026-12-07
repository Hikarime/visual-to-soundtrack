"""M0 check: does opensmile eGeMAPSv02 work here, and is it deterministic?

Generates a 45-second test tone with FFmpeg (mono, 16 kHz — the planned
decoding settings), extracts eGeMAPSv02 Functionals twice, and compares.
Run:  .venv\\Scripts\\python.exe scripts\\m0_check_opensmile.py
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import opensmile


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "tone.wav"
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=45",
             "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", str(wav)],
            check=True,
        )

        smile = opensmile.Smile(
            feature_set=opensmile.FeatureSet.eGeMAPSv02,
            feature_level=opensmile.FeatureLevel.Functionals,
        )
        a = smile.process_file(str(wav))
        b = smile.process_file(str(wav))

    print(f"Feature count: {a.shape[1]}")
    print("First 5 features:", list(a.columns[:5]))
    same = np.allclose(a.to_numpy(), b.to_numpy(), atol=1e-6, equal_nan=True)
    print(f"Deterministic (two runs equal): {same}")
    ok = a.shape[1] == 88 and same
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
