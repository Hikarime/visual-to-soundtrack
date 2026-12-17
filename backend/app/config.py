"""Application settings, read from environment variables (and a local .env file in development)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(REPO_ROOT / ".env", ".env"), extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_fallback_models: str = "gemini-3.1-flash-lite,gemini-3.5-flash"
    gemini_embedding_model: str = "gemini-embedding-001"
    embedding_dim: int = 768

    # Where chat requests go: "gemini" (native Gemini API, the default) or "openrouter" (the same Gemini models
    # through OpenRouter's OpenAI-compatible API, billed per token). Embeddings always use the native Gemini API.
    llm_provider: Literal["gemini", "openrouter"] = "gemini"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    mongo_url: str = "mongodb://localhost:27017"
    mongo_db: str = "visual_to_soundtrack"
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "cc_licenses"

    # Base URL the agent's prediction tool uses to call this API over HTTP.
    api_base_url: str = "http://localhost:8000"

    model_path: Path = APP_DIR / "artifacts" / "model.joblib"
    catalog_path: Path = REPO_ROOT / "catalog" / "catalog.json"
    audio_dir: Path = REPO_ROOT / "catalog" / "audio"
    rag_chunks_path: Path = REPO_ROOT / "rag" / "index" / "chunks.jsonl"
    media_dir: Path = REPO_ROOT / "media"

    @property
    def chat_models(self) -> list[str]:
        fallbacks = [m.strip() for m in self.gemini_fallback_models.split(",") if m.strip()]
        return [self.gemini_model, *fallbacks]

    def provider_model(self, model: str) -> str:
        """The model id the chat provider expects: OpenRouter names Gemini models google/<name>."""
        if self.llm_provider == "openrouter" and "/" not in model:
            return f"google/{model}"
        return model


@lru_cache
def get_settings() -> Settings:
    return Settings()
