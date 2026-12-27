"""Visual-to-Soundtrack API."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

from app.api import agent, predict, projects, qa, tracks
from app.config import get_settings
from app.services import catalog, db, emotion_model, media, rag

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    emotion_model.bundle()  # load the model once at startup
    catalog.tracks()
    await run_in_threadpool(media.drawtext_supported)  # warm the probe, so health checks answer at once
    try:
        rag.ensure_index()  # first start: load precomputed vectors into Qdrant
    except rag.RAGUnavailable as e:  # Qdrant down: start anyway and keep loading the index in the background
        logging.getLogger(__name__).error("RAG index not ready: %s", e)
        rag.retry_index_in_background()
    # rag.IndexConfigError (index built for another embedding model/dim) stops start-up on purpose
    yield
    await db.close()


app = FastAPI(
    title="Visual-to-Soundtrack API",
    description="Emotion-aware soundtrack recommendation: music-emotion prediction, "
    "Creative Commons license Q&A (RAG) and an agent that combines them.",
    version="latest",
    lifespan=lifespan,
)
app.include_router(predict.router)
app.include_router(tracks.router)
app.include_router(qa.router)
app.include_router(projects.router)
app.include_router(agent.router)


PROVIDERS = {"deepseek": "DeepSeek API", "openrouter": "OpenRouter", "gemini": "Gemini API"}


@app.get("/api/health", tags=["system"])
async def health() -> dict:
    s = get_settings()
    status = {"model": True, "catalog_tracks": len(catalog.tracks()),
              # where uploaded images and questions are sent (shown next to the upload box)
              "chat_provider": PROVIDERS[s.provider_of(s.chat_models[0])],
              "chat_model": s.provider_model(s.chat_models[0]),
              # tried in order when the chat model keeps failing, e.g. "Gemini API (gemini-3.5-flash-lite)"
              "chat_fallbacks": [f"{PROVIDERS[s.provider_of(m)]} ({s.provider_model(m)})" for m in s.chat_models[1:]],
              # required keys that are empty: the page then shows how to add them
              "missing_keys": s.missing_keys,
              # whether exported videos can show the end credit (the Docker image can)
              "video_credit": await run_in_threadpool(media.drawtext_supported)}
    try:
        await db.database().command("ping")
        status["mongo"] = True
    except Exception:
        status["mongo"] = False
    try:
        status["rag_chunks"] = rag.qdrant().count(rag.collection_name()).count
    except Exception:
        status["rag_chunks"] = 0
    return status
