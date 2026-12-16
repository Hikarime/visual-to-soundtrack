"""Music-emotion model: loads the bundle trained in the notebook and predicts valence/arousal."""

from __future__ import annotations

import hashlib
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from app.config import get_settings


@lru_cache
def bundle() -> dict:
    return joblib.load(get_settings().model_path)


def feature_names() -> list[str]:
    return bundle()["feature_names"]


def predict(rows: list[dict[str, float]]) -> list[dict]:
    """Predict for feature dicts keyed by feature name. Key order does not matter.

    Returns raw predictions plus values clipped to the [-1, 1] emotion space, and
    the equivalent on DEAM's original 1-9 scale.
    """
    names = feature_names()
    for i, row in enumerate(rows):
        missing = set(names) - row.keys()
        extra = row.keys() - set(names)
        if missing or extra:
            raise ValueError(f"row {i}: {len(missing)} missing and {len(extra)} unknown feature names")
    X = pd.DataFrame([[row[n] for n in names] for row in rows], columns=names, dtype=float)
    if not np.isfinite(X.to_numpy()).all():
        raise ValueError("features must be finite numbers")
    b = bundle()
    v_raw, a_raw = b["valence"].predict(X), b["arousal"].predict(X)
    out = []
    for v, a in zip(v_raw, a_raw):
        v_c, a_c = float(np.clip(v, -1, 1)), float(np.clip(a, -1, 1))
        out.append({
            "valence": round(v_c, 4),
            "arousal": round(a_c, 4),
            "valence_raw": round(float(v), 4),
            "arousal_raw": round(float(a), 4),
            "valence_1to9": round(v_c * 4 + 5, 2),
            "arousal_1to9": round(a_c * 4 + 5, 2),
        })
    return out


def info() -> dict:
    b = bundle()
    return {
        "algorithms": b["algorithms"],
        "test_metrics": b["test_metrics"],
        "label_mapping": b["label_mapping"],
        "feature_extraction": b["feature_extraction"],
        "trained_on": b.get("trained_on"),
        "n_features": len(b["feature_names"]),
        # lets a client check that it sends the features in the model's order and set
        "feature_names_sha256": hashlib.sha256("\n".join(b["feature_names"]).encode()).hexdigest(),
        "feature_names": b["feature_names"],
        "sklearn_version": b["sklearn_version"],
    }
