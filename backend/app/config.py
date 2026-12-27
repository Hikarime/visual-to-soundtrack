"""Application settings, read from environment variables (and a local .env file in development)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(REPO_ROOT / ".env", ".env"), extra="ignore",
                                      str_strip_whitespace=True)  # a key pasted with a space still works

    gemini_api_key: str = ""
    # Native Gemini API chat models (LLM_PROVIDER=gemini): the free tier's Flash-Lite, then fallbacks tried in
    # order on 429/5xx.
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_fallback_models: str = "gemini-3.1-flash-lite,gemini-3.5-flash"
    gemini_embedding_model: str = "gemini-embedding-001"
    embedding_dim: int = 768

    # Where chat requests (agent, licence answers, image analysis) go: "deepseek" (native DeepSeek API),
    # "openrouter" (both OpenAI-compatible, billed per token), "gemini" (native Gemini API, free tier possible),
    # or "auto": DeepSeek when DEEPSEEK_API_KEY is set, else OpenRouter when OPENROUTER_API_KEY is set, else
    # Gemini. Embeddings always use the native Gemini API.
    llm_provider: Literal["auto", "gemini", "openrouter", "deepseek"] = "auto"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    # The best of the OpenRouter comparison (eval/results/model_compare); names without a "/" are Gemini models.
    openrouter_model: str = "anthropic/claude-sonnet-5.5"
    openrouter_fallback_models: str = "google/gemini-4-hydrogen,anthropic/claude-haiku-5.5"
    # Native DeepSeek API (OpenAI-compatible); the default model, chosen on the agent scenarios
    # (eval/results/agent_review.md). deepseek-flash reads images, calls tools and returns JSON.
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-flash"
    # DeepSeek's other models cannot stand in for it (no image input), so its fallback is another vendor: names
    # starting with "gemini-" are served by the native Gemini API, whose key the app needs anyway.
    deepseek_fallback_models: str = "gemini-3.5-flash-lite"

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
    def provider(self) -> Literal["gemini", "openrouter", "deepseek"]:
        """The chat provider in effect (resolves "auto")."""
        if self.llm_provider == "auto":
            if self.deepseek_api_key:
                return "deepseek"
            return "openrouter" if self.openrouter_api_key else "gemini"
        return self.llm_provider

    @property
    def missing_keys(self) -> list[str]:
        """Environment variables of the required keys that are empty: Gemini's always (licence search uses its
        embeddings), and the chat provider's."""
        return [f"{p.upper()}_API_KEY" for p in dict.fromkeys(("gemini", self.provider)) if not getattr(self, f"{p}_api_key")]

    @property
    def chat_models(self) -> list[str]:
        """The provider's chat model, then its fallbacks."""
        if self.provider == "openrouter":
            first, rest = self.openrouter_model, self.openrouter_fallback_models
        elif self.provider == "deepseek":
            first, rest = self.deepseek_model, self.deepseek_fallback_models
        else:
            first, rest = self.gemini_model, self.gemini_fallback_models
        fallbacks = [m.strip() for m in rest.split(",") if m.strip()]
        if self.provider == "deepseek" and not self.gemini_api_key:  # a Gemini fallback needs its key
            fallbacks = [m for m in fallbacks if not m.startswith("gemini-")]
        return [first, *fallbacks]

    def provider_of(self, model: str) -> Literal["gemini", "openrouter", "deepseek"]:
        """The provider that serves one of chat_models: a Gemini fallback of DeepSeek goes to the Gemini API."""
        if self.provider == "deepseek" and model.startswith("gemini-") and model != self.deepseek_model:
            return "gemini"
        return self.provider

    def provider_model(self, model: str) -> str:
        """The model id the chat provider expects: OpenRouter names Gemini models google/<name>."""
        if self.provider == "openrouter" and "/" not in model:
            return f"google/{model}"
        return model

@lru_cache
def get_settings() -> Settings:
    return Settings()
