"""Recommendation: filter by license and use -> predict emotion -> clip -> rank by distance."""

from __future__ import annotations

import math
from collections.abc import Callable

from app.services import catalog, licensing

MAX_DISTANCE = 2 * math.sqrt(2)  # diagonal of the [-1, 1] x [-1, 1] emotion plane


def recommend(
    target_valence: float,
    target_arousal: float,
    use: str,
    predict_fn: Callable[[list[str]], list[dict]],
    k: int = 5,
) -> dict:
    """Rank catalog tracks by emotion distance to the target.

    predict_fn receives track IDs and returns one prediction dict per ID (clipped
    valence/arousal); the agent passes a function that calls POST /api/predict.
    """
    eligible, excluded = [], []
    for track in catalog.tracks().values():
        verdict = licensing.check(track["license"]["code"], use)
        if verdict["allowed"]:
            eligible.append(track)
        else:
            excluded.append({"track_id": track["track_id"], "title": track["title"],
                             "license": track["license"]["code"], "reason": verdict["reason"]})

    preds = predict_fn([t["track_id"] for t in eligible]) if eligible else []
    ranked = []
    for track, p in zip(eligible, preds):
        d = math.dist((p["valence"], p["arousal"]), (target_valence, target_arousal))
        ranked.append({
            **catalog.public(track),
            "predicted_valence": p["valence"],
            "predicted_arousal": p["arousal"],
            "distance": round(d, 4),
            "emotion_proximity": round(1 - d / MAX_DISTANCE, 4),
        })
    ranked.sort(key=lambda r: r["distance"])
    return {
        "target": {"valence": target_valence, "arousal": target_arousal},
        "use": use,
        "recommendations": ranked[:k],
        "excluded": excluded,
        "eligible_count": len(eligible),
    }
