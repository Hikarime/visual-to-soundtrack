"""Image + intent -> mood words -> target valence/arousal, using the configured chat model's vision with a fixed vocabulary."""

from __future__ import annotations

from enum import Enum

from google.genai import types
from pydantic import BaseModel, Field

from app.services import llm, mood

MoodWord = Enum("MoodWord", {w: w for w in mood.MOODS}, type=str)

PROMPT = (
    "You help choose background music for an image.\n"
    "1. Describe the scene, the visual style, and the colours and lighting in one short sentence each.\n"
    "2. Choose 1-3 mood words that the IMAGE conveys, from the allowed list, with weights 0-1.\n"
    "3. Read the USER INTENT. If it names a desired mood or feeling, map it to 1-3 allowed mood words "
    "(intent_moods). If it does not mention a mood, return an empty intent_moods list.\n"
    "4. Explain your choice in one or two sentences.\n"
    "Allowed mood words: " + ", ".join(mood.MOODS) + "\n\nUSER INTENT: "
)


class MoodChoice(BaseModel):
    word: MoodWord
    weight: float = Field(ge=0, le=1)


class ImageAnalysis(BaseModel):
    scene_description: str
    visual_style: str
    colors_and_lighting: str
    image_moods: list[MoodChoice]
    intent_moods: list[MoodChoice]
    reasoning: str


def analyze(image_bytes: bytes, mime_type: str, intent: str) -> dict:
    resp = llm.generate(
        [types.Part.from_bytes(data=image_bytes, mime_type=mime_type), PROMPT + (intent or "(none)")],
        types.GenerateContentConfig(response_mime_type="application/json", response_schema=ImageAnalysis,
                                    temperature=0.2),
    )
    parsed = resp.parsed
    if not isinstance(parsed, ImageAnalysis):
        raise llm.LLMUnavailable("image analysis returned no usable result")
    data = parsed.model_dump(mode="json")
    image_target = mood.target(data["image_moods"])
    intent_target = mood.target(data["intent_moods"])
    final = intent_target or image_target or {"valence": 0.0, "arousal": 0.0}
    return {
        **data,
        "image_target": image_target,
        "intent_target": intent_target,
        "target": final,
        "target_source": "intent" if intent_target else ("image" if image_target else "neutral"),
        "model": resp.model_version,
    }
