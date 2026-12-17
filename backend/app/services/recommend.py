"""Recommendation: filter by license and use -> predict emotion -> clip -> rank by distance."""

from __future__ import annotations

import math
from collections.abc import Callable

from app.services import catalog, licensing

MAX_DISTANCE = 2 * math.sqrt(2)  # diagonal of the [-1, 1] x [-1, 1] emotion plane


def compare_to_target(valence: float, arousal: float, target_valence: float, target_arousal: float) -> str:
    """How a prediction differs from the target, in words, so replies do not have to work out the direction."""
    def part(name: str, diff: float, up: str, down: str) -> str:
        if abs(diff) < 0.005:
            return f"{name} on target"
        return f"{name} {abs(diff):.2f} {'higher' if diff > 0 else 'lower'} ({up if diff > 0 else down})"

    dv, da = valence - target_valence, arousal - target_arousal
    if abs(dv) < 0.005 and abs(da) < 0.005:
        return "on target in valence and arousal"
    if abs(abs(dv) - abs(da)) < 0.005:
        larger = "about equal"
    else:
        larger = "valence" if abs(dv) > abs(da) else "arousal"
    return (f"{part('valence', dv, 'happier', 'sadder')}, {part('arousal', da, 'more energetic', 'calmer')} "
            f"than the target; larger gap: {larger}")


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
            "vs_target": compare_to_target(p["valence"], p["arousal"], target_valence, target_arousal),
        })
    ranked.sort(key=lambda r: r["distance"])
    for i, r in enumerate(ranked, 1):
        r["rank"] = i  # 1 = closest to the target overall
    return {
        "target": {"valence": target_valence, "arousal": target_arousal},
        "use": use,
        "recommendations": ranked[:k],
        "excluded": excluded,
        "eligible_count": len(eligible),
    }
