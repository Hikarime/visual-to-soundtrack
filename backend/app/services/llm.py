"""Hosted LLM access with retry and model fallback.

Chat requests go to the native DeepSeek API, the native Gemini API or OpenRouter (DeepSeek and OpenRouter are
OpenAI-compatible), as LLM_PROVIDER selects. Each call tries the configured models in order (with DeepSeek, its
Gemini fallback goes to the Gemini API). A model is retried twice with growing back-off on 429/5xx or a lost
connection; after a timeout the next model is tried at once. Callers get the same response attributes (text,
parsed, model_version) from all of them.
Embeddings always use the native Gemini API, so the RAG index does not depend on the chat provider.
"""

from __future__ import annotations

import base64
import json
import logging
import re
import threading
import time
from dataclasses import dataclass
import functools
from functools import lru_cache
from typing import Any

import httpx
import httpx2
import openai
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from app.config import get_settings

log = logging.getLogger(__name__)
RETRIES_PER_MODEL = 2
BACKOFF_SECONDS = (2, 5)
CHAT_TIMEOUT_S = 120
AGENT_TIMEOUT_S = 60  # one step of the agent; its client repeats a timed-out request, and a run has several steps
# Output cap per request (OpenRouter and DeepSeek). OpenRouter checks each in-flight request against the remaining credit using an
# estimate based on max_tokens (a fixed estimate without it), so with a low balance parallel requests were
# refused (HTTP 402) although each costs a few cents. Replies here are short (JSON image reading, a cited
# answer, a reply under 220 words), with room for the model's own reasoning; a reply cut off at the cap is
# treated as a failure.
CHAT_MAX_TOKENS = 8192


class LLMUnavailable(RuntimeError):
    """Raised when every configured model failed."""


class KeyProblem(LLMUnavailable):
    """An API key is missing or refused. The page shows this message as it is, because only a new key helps."""

    def __init__(self, name: str, refused: bool = False):
        what = f"not accepted: the provider refused {name}. Check it" if refused else f"missing: {name} is empty. Add it"
        super().__init__(f"API key {what} in the .env file, run docker compose up -d again, then reload this page.")


def require_key(settings, provider: str) -> str:
    """The provider's key. An empty key, or one with characters that cannot be sent in a request header, is
    reported here: the HTTP client's own error would repeat the key."""
    name, key = f"{provider.upper()}_API_KEY", getattr(settings, f"{provider}_api_key")
    if not key:
        raise KeyProblem(name)
    if not (key.isascii() and key.isprintable()):
        raise KeyProblem(name, refused=True)
    return key


def refused_key(e: BaseException | None) -> str | None:
    """The environment variable of the key a provider refused, or None for any other failure. The agent's
    client wraps provider errors, so the causes are checked too."""
    while e is not None:
        if isinstance(e, openai.AuthenticationError):
            return "OPENROUTER_API_KEY" if get_settings().provider == "openrouter" else "DEEPSEEK_API_KEY"
        # Google answers 400 for a wrong key and 403 for a blocked one, but also 403 for other permissions.
        if isinstance(e, errors.APIError) and (e.code == 401 or e.code in (400, 403) and re.search("api[ _]key", str(e), re.I)):
            return "GEMINI_API_KEY"
        e = e.__cause__
    return None


class EmptyReply(RuntimeError):
    """A completion without usable content: retried (status 503), or, for a refusal, the next model is tried."""

    def __init__(self, message: str, code: int = 503):
        super().__init__(message)
        self.code = code


@dataclass
class ChatResponse:
    """The attributes callers read from a Gemini response, for answers from the OpenAI-compatible APIs."""

    text: str | None
    parsed: Any
    model_version: str | None


def shared(fn):
    """Build a client once and reuse it. The first build is serialised: the agent runs tool calls in parallel,
    and concurrent first calls would each build a client, keep one, and garbage-collect the others, whose
    finalisers close the connection pool a request is still using ("the client has been closed")."""
    cached, lock = lru_cache(fn), threading.Lock()

    @functools.wraps(fn)
    def get():
        with lock:
            return cached()
    get.cache_clear = cached.cache_clear
    return get


@shared
def client() -> genai.Client:
    key = require_key(get_settings(), "gemini")
    return genai.Client(api_key=key, http_options=types.HttpOptions(timeout=CHAT_TIMEOUT_S * 1000))  # milliseconds


@shared
def openrouter_client() -> openai.OpenAI:
    s = get_settings()
    # Retries are handled by _with_fallback, so the SDK's own retries are turned off.
    return openai.OpenAI(api_key=require_key(s, "openrouter"), base_url=s.openrouter_base_url,
                         max_retries=0, timeout=CHAT_TIMEOUT_S)


@shared
def deepseek_client() -> openai.OpenAI:
    s = get_settings()
    return openai.OpenAI(api_key=require_key(s, "deepseek"), base_url=s.deepseek_base_url,
                         max_retries=0, timeout=CHAT_TIMEOUT_S)


# DeepSeek's thinking mode is on by default; with tool calls it needs the reasoning sent back every turn.
# The replies here are short, so it is turned off.
DEEPSEEK_EXTRA = {"thinking": {"type": "disabled"}}

RETRYABLE = {408, 409, 429}
# The Gemini SDK passes on its HTTP library's own errors for a timeout or a lost connection.
TRANSPORT_ERRORS = (httpx.TransportError, httpx2.TransportError)
TIMEOUTS = (httpx.TimeoutException, httpx2.TimeoutException, openai.APITimeoutError)


_catalogue: dict[str, frozenset[str]] | None = None
_catalogue_lock = threading.Lock()


def openrouter_supports(model_id: str, param: str) -> bool:
    """Whether OpenRouter lists a request parameter (e.g. temperature) for a model. Read once from the public
    model catalogue. When the catalogue cannot be read (tried again on the next call) or does not list the model,
    the parameter is assumed supported."""
    global _catalogue
    with _catalogue_lock:
        if _catalogue is None:
            try:
                resp = httpx.get(f"{get_settings().openrouter_base_url}/models", timeout=15)
                resp.raise_for_status()
                _catalogue = {m["id"]: frozenset(m.get("supported_parameters") or [])
                              for m in resp.json()["data"]}
            except (httpx.HTTPError, KeyError, TypeError, ValueError) as e:
                log.warning("could not read the OpenRouter model catalogue: %s", e)
                return True
        catalogue = _catalogue
    params = catalogue.get(model_id)
    return params is None or param in params


def _status(e: Exception) -> int:
    if isinstance(e, EmptyReply):
        return e.code
    if isinstance(e, errors.APIError):
        return e.code or 0
    if isinstance(e, openai.APIStatusError):
        return e.status_code
    if isinstance(e, (openai.APIConnectionError, *TRANSPORT_ERRORS)):
        return 503
    return 0


def _with_fallback(call, models: list[str]):
    last: Exception | None = None
    key_problem: KeyProblem | None = None
    for model in models:
        for attempt in range(RETRIES_PER_MODEL + 1):
            try:
                return call(model)
            except KeyProblem as e:
                last, key_problem = e, key_problem or e
                break  # another provider may still have its key
            except (errors.APIError, openai.APIError, EmptyReply, *TRANSPORT_ERRORS) as e:
                last = e
                if name := refused_key(e):
                    key_problem = key_problem or KeyProblem(name, refused=True)
                if isinstance(e, TIMEOUTS):
                    break  # waiting again could outlast the proxy's limit (600 s): try the next model
                code = _status(e)
                if not (code in RETRYABLE or 500 <= code < 600):
                    break  # e.g. 400/404: this model cannot serve the request, try the next one
                if attempt < RETRIES_PER_MODEL:
                    time.sleep(BACKOFF_SECONDS[attempt])
        log.warning("model %s failed: %s", model, last)
    if key_problem:
        raise key_problem
    raise LLMUnavailable(f"All models failed: {last}")


def _openai_messages(contents, config: types.GenerateContentConfig | None) -> list[dict]:
    """Gemini-style contents (a string, or a list of strings and inline-data parts) as chat messages."""
    messages: list[dict] = []
    system = config.system_instruction if config else None
    if system is not None:
        if not isinstance(system, str):
            raise TypeError("only a string system_instruction is supported for chat messages")
        messages.append({"role": "system", "content": system})
    content: list[dict] = []
    for part in contents if isinstance(contents, list) else [contents]:
        if isinstance(part, str):
            content.append({"type": "text", "text": part})
        elif isinstance(part, types.Part) and part.inline_data is not None:
            data = base64.b64encode(part.inline_data.data).decode()
            content.append({"type": "image_url",
                            "image_url": {"url": f"data:{part.inline_data.mime_type};base64,{data}"}})
        elif isinstance(part, types.Part) and part.text is not None:
            content.append({"type": "text", "text": part.text})
        else:
            raise TypeError(f"unsupported content part for chat messages: {type(part).__name__}")
    messages.append({"role": "user", "content": content})
    return messages


def _json_text(text: str) -> str:
    """The JSON object in a reply, without a Markdown code fence around it."""
    m = re.fullmatch(r"\s*```(?:json)?\s*(.*?)\s*```\s*", text, re.S | re.I)
    return m.group(1) if m else text


def strict_schema(schema: dict) -> dict:
    """A Pydantic JSON schema in the form strict structured output requires: every object closes its
    properties (additionalProperties false) and lists all of them as required. $defs, $ref, enums and
    numeric limits are kept."""

    def fix(node):
        if isinstance(node, dict):
            node = {k: fix(v) for k, v in node.items()}
            if node.get("type") == "object" and "properties" in node:
                node["additionalProperties"] = False
                node["required"] = list(node["properties"])
            return node
        if isinstance(node, list):
            return [fix(v) for v in node]
        return node

    return fix(schema)


def _openrouter_generate(model: str, contents, config: types.GenerateContentConfig | None) -> ChatResponse:
    kwargs: dict[str, Any] = {}
    model_id = get_settings().provider_model(model)
    schema = config.response_schema if config else None
    # Some models (e.g. reasoning models) take no temperature; with require_parameters below, sending it
    # anyway would leave no provider to serve the request.
    if config and config.temperature is not None and openrouter_supports(model_id, "temperature"):
        kwargs["temperature"] = config.temperature
    if isinstance(schema, type) and issubclass(schema, BaseModel):
        kwargs["response_format"] = {"type": "json_schema", "json_schema": {
            "name": schema.__name__, "schema": strict_schema(schema.model_json_schema()), "strict": True}}
        # Route only to providers that honour the requested output format.
        kwargs["extra_body"] = {"provider": {"require_parameters": True}}
    elif config and config.response_mime_type == "application/json":
        kwargs["response_format"] = {"type": "json_object"}
    resp = openrouter_client().chat.completions.create(
        model=model_id, messages=_openai_messages(contents, config), max_tokens=CHAT_MAX_TOKENS, **kwargs)
    return _finish(model, schema, resp)


def _deepseek_generate(model: str, contents, config: types.GenerateContentConfig | None) -> ChatResponse:
    schema = config.response_schema if config else None
    kwargs: dict[str, Any] = {"extra_body": DEEPSEEK_EXTRA}
    if config and config.temperature is not None:
        kwargs["temperature"] = config.temperature
    if schema or (config and config.response_mime_type == "application/json"):
        kwargs["response_format"] = {"type": "json_object"}
    resp = deepseek_client().chat.completions.create(
        model=model, messages=_deepseek_messages(contents, config, schema), max_tokens=CHAT_MAX_TOKENS, **kwargs)
    return _finish(model, schema, resp)


def _deepseek_messages(contents, config, schema) -> list[dict]:
    """DeepSeek's JSON mode takes no schema and needs the word JSON in the prompt: the system prompt says so and,
    when there is a schema, gives it to follow."""
    messages = _openai_messages(contents, config)
    if isinstance(schema, type) and issubclass(schema, BaseModel):
        rule = ("Reply with one JSON object only, matching this JSON schema exactly (all fields required):\n"
                + json.dumps(strict_schema(schema.model_json_schema())))
    elif config and config.response_mime_type == "application/json":
        rule = "Reply with one JSON object only."
    else:
        return messages
    if messages[0]["role"] == "system":
        messages[0] = {"role": "system", "content": messages[0]["content"] + "\n\n" + rule}
    else:
        messages.insert(0, {"role": "system", "content": rule})
    return messages


def _finish(model: str, schema, resp) -> ChatResponse:
    choice = resp.choices[0] if resp.choices else None
    message = getattr(choice, "message", None)
    if getattr(message, "refusal", None) or getattr(choice, "finish_reason", None) == "content_filter":
        raise EmptyReply("the model refused or the reply was filtered", code=400)
    if getattr(choice, "finish_reason", None) == "length":  # truncated JSON or answer: use another model
        raise EmptyReply("the reply was cut off at the output limit", code=400)
    text = message.content if message is not None else None
    if not text or not text.strip():
        raise EmptyReply("the model returned no content")
    parsed = None
    if isinstance(schema, type) and issubclass(schema, BaseModel):
        try:
            parsed = schema.model_validate_json(_json_text(text))
        except ValidationError as e:  # not usable: let the next model (e.g. DeepSeek's Gemini fallback) answer
            log.warning("model %s returned JSON that does not match %s: %s", model, schema.__name__, str(e)[:200])
            raise EmptyReply(f"the reply does not match {schema.__name__}", code=400) from e
    return ChatResponse(text=text, parsed=parsed, model_version=resp.model)


def generate(contents, config: types.GenerateContentConfig | None = None):
    """generate_content with retry + fallback. The served model is in response.model_version."""
    settings = get_settings()

    def call(model: str):
        provider = settings.provider_of(model)
        if provider == "openrouter":
            return _openrouter_generate(model, contents, config)
        if provider == "deepseek":
            return _deepseek_generate(model, contents, config)
        resp = client().models.generate_content(model=model, contents=contents, config=config)
        if config and config.response_schema and resp.parsed is None:  # cut off or malformed: use another model
            raise EmptyReply("the reply does not match the expected structure", code=400)
        return resp

    return _with_fallback(call, settings.chat_models)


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
