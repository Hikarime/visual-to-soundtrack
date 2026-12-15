"""Gemini API access with retry and model fallback.

Gemini models regularly return HTTP 503 ("high demand"). Each call tries the
configured models in order; a model is retried twice with growing back-off
before moving to the next one.
"""

from __future__ import annotations

import logging
import time
from functools import lru_cache

from google import genai
from google.genai import errors, types

from app.config import get_settings

log = logging.getLogger(__name__)
RETRIES_PER_MODEL = 2
BACKOFF_SECONDS = (2, 5)


class LLMUnavailable(RuntimeError):
    """Raised when every configured Gemini model failed."""


@lru_cache
def client() -> genai.Client:
    key = get_settings().gemini_api_key
    if not key:
        raise LLMUnavailable("GEMINI_API_KEY is not set")
    return genai.Client(api_key=key)


def _with_fallback(call, models: list[str]):
    last: Exception | None = None
    for model in models:
        for attempt in range(RETRIES_PER_MODEL + 1):
            try:
                return call(model)
            except errors.APIError as e:
                last = e
                if not (e.code == 429 or 500 <= (e.code or 0) < 600):
                    break  # e.g. 400/404: this model cannot serve the request, try the next one
                if attempt < RETRIES_PER_MODEL:
                    time.sleep(BACKOFF_SECONDS[attempt])
        log.warning("Gemini model %s failed: %s", model, last)
    raise LLMUnavailable(f"All Gemini models failed: {last}")


def generate(contents, config: types.GenerateContentConfig | None = None) -> types.GenerateContentResponse:
    """generate_content with retry + fallback. The served model is in response.model_version."""
    return _with_fallback(
        lambda m: client().models.generate_content(model=m, contents=contents, config=config),
        get_settings().chat_models,
    )


def embed(texts: list[str], task_type: str = "RETRIEVAL_DOCUMENT") -> list[list[float]]:
    """Embed texts with the configured embedding model (batched)."""
    settings = get_settings()
    model = settings.gemini_embedding_model
    out: list[list[float]] = []
    for i in range(0, len(texts), 50):
        batch = texts[i : i + 50]
        resp = _with_fallback(
            lambda m: client().models.embed_content(
                model=m, contents=batch,
                config=types.EmbedContentConfig(task_type=task_type, output_dimensionality=settings.embedding_dim),
            ),
            [model],
        )
        out.extend(e.values for e in resp.embeddings)
    return out
