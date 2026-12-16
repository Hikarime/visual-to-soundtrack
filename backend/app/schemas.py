"""Request and response models for the public API."""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class PredictRequest(BaseModel):
    """Either catalog track IDs or one raw feature vector (88 eGeMAPSv02 functionals + 768 MERT values, by name)."""

    model_config = {"json_schema_extra": {"examples": [{"track_ids": ["mac_winter_chimes", "sb_penumbra"]}]}}

    track_ids: list[str] | None = Field(default=None, max_length=200, examples=[["mac_winter_chimes"]])
    features: dict[str, float] | None = Field(
        default=None, description="All model feature values keyed by feature name (see GET /api/model/info)"
    )

    @model_validator(mode="after")
    def exactly_one(self):
        if (self.track_ids is None) == (self.features is None):
            raise ValueError("provide exactly one of 'track_ids' or 'features'")
        if self.track_ids is not None and not self.track_ids:
            raise ValueError("'track_ids' must not be empty")
        return self


class Prediction(BaseModel):
    track_id: str | None = None
    valence: float = Field(description="Predicted valence, clipped to [-1, 1]")
    arousal: float = Field(description="Predicted arousal, clipped to [-1, 1]")
    valence_raw: float
    arousal_raw: float
    valence_1to9: float
    arousal_1to9: float


class PredictResponse(BaseModel):
    model: dict[str, str]
    scale: str = "[-1, 1]; 1-9 values use DEAM's original rating scale"
    predictions: list[Prediction]


class QARequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000,
                          examples=["Can I use CC BY-NC music in a monetized YouTube video?"])


class Citation(BaseModel):
    ref: int
    title: str
    section: str
    url: str
    license: str | None = Field(default=None, description="The licence the passage belongs to; null for general documents")


class QAResponse(BaseModel):
    answer: str
    citations: list[Citation]
    insufficient_context: bool
    retrieved: list[dict]
    model: str | None = None
