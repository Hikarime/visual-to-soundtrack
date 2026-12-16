"""Prediction endpoints: the trained music-emotion model served over HTTP."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from app.schemas import PredictRequest, PredictResponse
from app.services import catalog, db, emotion_model, mood

router = APIRouter(prefix="/api", tags=["prediction"])
log = logging.getLogger(__name__)


@router.post("/predict", response_model=PredictResponse, summary="Predict music valence and arousal")
async def predict(req: PredictRequest) -> PredictResponse:
    """Predict perceived **valence** (negative → positive) and **arousal** (calm → energetic).

    Send either catalog `track_ids` (their precomputed features are used) or one `features` object with
    every model feature by name: 88 eGeMAPSv02 functionals plus 768 MERT layer values
    (`GET /api/model/info` lists the names). Values are clipped to [-1, 1]; the raw
    model output and DEAM's 1–9 scale are also returned.
    """
    if req.track_ids is not None:
        unknown = [t for t in req.track_ids if catalog.get(t) is None]
        if unknown:
            raise HTTPException(404, f"unknown track_ids: {unknown}")
        rows = [catalog.get(t)["features"] for t in req.track_ids]
        ids: list[str | None] = list(req.track_ids)
    else:
        rows, ids = [req.features], [None]

    try:
        preds = emotion_model.predict(rows)
    except ValueError as e:
        raise HTTPException(422, str(e)) from e

    items = [{"track_id": i, **p} for i, p in zip(ids, preds)]
    try:
        await db.database().predictions.insert_one({
            "created_at": db.now(),
            "input": {"track_ids": req.track_ids} if req.track_ids else {"features": "raw vector"},
            "predictions": items,
        })
    except Exception as e:  # prediction still succeeds if the database is down
        log.warning("could not store prediction: %s", e)
    return PredictResponse(model=emotion_model.bundle()["algorithms"], predictions=items)


@router.get("/moods", summary="The mood vocabulary and each word's valence/arousal anchor")
async def moods() -> dict[str, dict[str, float]]:
    """Image analysis and the user's own words are both mapped through this table."""
    return {w: {"valence": v, "arousal": a} for w, (v, a) in mood.MOODS.items()}


@router.get("/model/info", summary="Model details and held-out test metrics")
async def model_info() -> dict:
    return emotion_model.info()
