"""Chat provider switch: the OpenRouter path returns what callers read from a Gemini response."""

import time
from types import SimpleNamespace

import httpx
import openai
import pytest
from google.genai import types
from pydantic import BaseModel

from app.config import Settings
from app.services import agent, image_analysis, llm, rag

PROVIDER_ENV = ("LLM_PROVIDER", "GEMINI_MODEL", "GEMINI_FALLBACK_MODELS", "OPENROUTER_API_KEY", "OPENROUTER_BASE_URL",
                "OPENROUTER_MODEL", "OPENROUTER_FALLBACK_MODELS")


@pytest.fixture(autouse=True)
def _no_provider_env(monkeypatch):
    """Settings also read process environment variables: keep the tests independent of the shell."""
    for name in PROVIDER_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(llm, "_catalogue", {})  # no network: unlisted models accept every parameter


class Pick(BaseModel):
    word: str
    weight: float


def _settings(**kw) -> Settings:
    values = {"llm_provider": "openrouter", "openrouter_api_key": "test-key", "gemini_api_key": "",
              "openrouter_model": "gemini-3.5-flash-lite",
              "openrouter_fallback_models": "gemini-3.1-flash-lite,gemini-3.5-flash", **kw}
    return Settings(_env_file=None, **values)


class FakeCompletions:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls: list[dict] = []

    def create(self, **kw):
        self.calls.append(kw)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        if isinstance(reply, SimpleNamespace):  # a whole message, e.g. a refusal
            return SimpleNamespace(choices=[SimpleNamespace(message=reply)], model=kw["model"])
        if reply is None:  # no choices at all
            return SimpleNamespace(choices=[], model=kw["model"])
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=reply, refusal=None))],
                               model=kw["model"])


def _use_openrouter(monkeypatch, replies, **kw) -> FakeCompletions:
    completions = FakeCompletions(replies)
    monkeypatch.setattr(llm, "get_settings", lambda: _settings(**kw))
    monkeypatch.setattr(llm, "openrouter_client", lambda: SimpleNamespace(chat=SimpleNamespace(completions=completions)))
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    return completions


def _error(cls, status: int):
    return cls("fail", response=httpx.Response(status, request=httpx.Request("POST", "https://openrouter.test")),
               body=None)


def test_openrouter_names_gemini_models_with_the_google_prefix():
    assert _settings().provider_model("gemini-3.5-flash-lite") == "google/gemini-3.5-flash-lite"
    assert _settings().provider_model("google/gemini-3.5-flash") == "google/gemini-3.5-flash"
    assert Settings(_env_file=None).provider_model("gemini-3.5-flash-lite") == "gemini-3.5-flash-lite"


def test_structured_answer_with_image_through_openrouter(monkeypatch):
    calls = _use_openrouter(monkeypatch, ['```JSON\n{"word": "calm", "weight": 0.8}\n```'])
    resp = llm.generate(
        [types.Part.from_bytes(data=b"\x89PNG", mime_type="image/png"), "Pick a mood."],
        types.GenerateContentConfig(system_instruction="Be brief.", response_mime_type="application/json",
                                    response_schema=Pick, temperature=0.2),
    )
    assert resp.parsed == Pick(word="calm", weight=0.8)
    assert resp.model_version == "google/gemini-3.5-flash-lite"
    sent = calls.calls[0]
    assert sent["model"] == "google/gemini-3.5-flash-lite" and sent["temperature"] == 0.2
    assert sent["max_tokens"] == llm.OPENROUTER_MAX_TOKENS  # caps the credit held per in-flight request
    schema = sent["response_format"]["json_schema"]["schema"]
    assert schema["additionalProperties"] is False and schema["required"] == ["word", "weight"]
    system, user = sent["messages"]
    assert system == {"role": "system", "content": "Be brief."}
    assert user["content"][0]["image_url"]["url"].startswith("data:image/png;base64,")
    assert user["content"][1] == {"type": "text", "text": "Pick a mood."}


def test_json_that_does_not_match_the_schema_is_not_parsed(monkeypatch):
    _use_openrouter(monkeypatch, ['{"word": "calm"}'])
    resp = llm.generate("Pick.", types.GenerateContentConfig(response_mime_type="application/json",
                                                             response_schema=Pick))
    assert resp.parsed is None and resp.text == '{"word": "calm"}'


def test_schemas_sent_in_strict_mode_close_every_object():
    for model in (image_analysis.ImageAnalysis, rag._Answer):
        schema = llm.strict_schema(model.model_json_schema())
        objects = [schema, *schema.get("$defs", {}).values()]
        for obj in (o for o in objects if o.get("type") == "object"):
            assert obj["additionalProperties"] is False
            assert sorted(obj["required"]) == sorted(obj["properties"])
    mood = llm.strict_schema(image_analysis.ImageAnalysis.model_json_schema())["$defs"]["MoodChoice"]
    assert mood["properties"]["weight"]["minimum"] == 0 and "$ref" in mood["properties"]["word"]


def test_empty_completions_are_retried_then_fall_back(monkeypatch):
    calls = _use_openrouter(monkeypatch, [None, "", "  ", "ok"], openrouter_fallback_models="gemini-3.5-flash")
    assert llm.generate("Hi.").text == "ok"
    assert [c["model"] for c in calls.calls] == ["google/gemini-3.5-flash-lite"] * 3 + ["google/gemini-3.5-flash"]


def test_a_refusal_moves_to_the_next_model_without_retrying(monkeypatch):
    calls = _use_openrouter(monkeypatch, [SimpleNamespace(content=None, refusal="no"), "ok"],
                            openrouter_fallback_models="gemini-3.5-flash")
    assert llm.generate("Hi.").text == "ok"
    assert [c["model"] for c in calls.calls] == ["google/gemini-3.5-flash-lite", "google/gemini-3.5-flash"]


def test_a_filtered_reply_moves_to_the_next_model_without_retrying(monkeypatch):
    calls = _use_openrouter(monkeypatch, ["ok"], openrouter_fallback_models="gemini-3.5-flash")
    create = calls.create

    def filtered_first(**kw):
        if not calls.calls:
            calls.calls.append(kw)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="", refusal=None),
                                                            finish_reason="content_filter")], model=kw["model"])
        return create(**kw)

    calls.create = filtered_first
    assert llm.generate("Hi.").text == "ok"
    assert [c["model"] for c in calls.calls] == ["google/gemini-3.5-flash-lite", "google/gemini-3.5-flash"]


def test_request_timeout_status_is_retried(monkeypatch):
    calls = _use_openrouter(monkeypatch, [_error(openai.APIStatusError, 408), "ok"])
    assert llm.generate("Hi.").text == "ok"
    assert [c["model"] for c in calls.calls] == ["google/gemini-3.5-flash-lite"] * 2


def test_rate_limit_is_retried_then_falls_back_to_the_next_model(monkeypatch):
    calls = _use_openrouter(monkeypatch, [_error(openai.RateLimitError, 429)] * 3 + ["ok"],
                            openrouter_fallback_models="gemini-3.5-flash")
    assert llm.generate("Hi.").text == "ok"
    assert [c["model"] for c in calls.calls] == ["google/gemini-3.5-flash-lite"] * 3 + ["google/gemini-3.5-flash"]


def test_payment_error_moves_on_without_retrying_and_reports_the_failure(monkeypatch):
    calls = _use_openrouter(monkeypatch, [_error(openai.APIStatusError, 402)] * 2,
                            openrouter_fallback_models="gemini-3.5-flash")
    with pytest.raises(llm.LLMUnavailable):
        llm.generate("Hi.")
    assert len(calls.calls) == 2


def test_agent_uses_an_openai_compatible_model_for_openrouter(monkeypatch):
    monkeypatch.setattr(agent, "get_settings", lambda: _settings())
    model = agent._chat_model("gemini-3.5-flash-lite")
    assert isinstance(model, agent.ChatOpenAI)
    assert model.model_name == "google/gemini-3.5-flash-lite"
    assert str(model.openai_api_base) == "https://openrouter.ai/api/v1"
    assert model.request_timeout == llm.OPENROUTER_TIMEOUT_S


def test_agent_reports_a_missing_openrouter_key(monkeypatch):
    monkeypatch.setattr(agent, "get_settings", lambda: _settings(openrouter_api_key=""))
    with pytest.raises(llm.LLMUnavailable):
        agent._chat_model("gemini-3.5-flash-lite")


def test_temperature_is_left_out_for_models_that_do_not_take_it(monkeypatch):
    calls = _use_openrouter(monkeypatch, ['{"word": "calm", "weight": 0.8}', '{"word": "calm", "weight": 0.8}'],
                            openrouter_model="anthropic/claude-haiku-5.5")
    monkeypatch.setattr(llm, "_catalogue", {"anthropic/claude-haiku-5.5": frozenset({"tools", "response_format"}),
                                            "google/gemini-3.8-flash": frozenset({"temperature"})})
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=Pick, temperature=0.2)
    assert llm.generate("pick a word", config).parsed == Pick(word="calm", weight=0.8)
    assert "temperature" not in calls.calls[0]
    monkeypatch.setattr(llm, "get_settings", lambda: _settings(openrouter_model="gemini-3.8-flash"))
    llm.generate("pick a word", config)
    assert calls.calls[1]["temperature"] == 0.2


def test_unreadable_catalogue_keeps_the_temperature(monkeypatch):
    monkeypatch.setattr(llm, "_catalogue", None)
    monkeypatch.setattr(llm, "get_settings", lambda: _settings())

    def offline(*a, **kw):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(llm.httpx, "get", offline)
    assert llm.openrouter_supports("anthropic/claude-haiku-5.5", "temperature")
    assert llm._catalogue is None  # a failed read is tried again next time


def test_agent_model_without_temperature_support(monkeypatch):
    monkeypatch.setattr(agent, "get_settings", lambda: _settings())
    monkeypatch.setattr(llm, "_catalogue", {"openai/gpt-6-luna": frozenset({"tools"})})
    assert agent._chat_model("openai/gpt-6-luna").temperature is None
    assert agent._chat_model("gemini-3.5-flash-lite").temperature == 0.2


def test_auto_provider_follows_the_openrouter_key():
    assert Settings(_env_file=None, openrouter_api_key="k").provider == "openrouter"
    assert Settings(_env_file=None, openrouter_api_key="k").chat_models[0] == "anthropic/claude-sonnet-5.5"
    free = Settings(_env_file=None)
    assert free.provider == "gemini" and free.chat_models[0] == "gemini-3.5-flash-lite"
    # .env copied from .env.example with only the Gemini key filled in: OPENROUTER_API_KEY= is empty
    assert Settings(_env_file=None, gemini_api_key="g", openrouter_api_key="").provider == "gemini"
    assert Settings(_env_file=None, llm_provider="gemini", openrouter_api_key="k").provider == "gemini"


def test_shared_client_is_built_once_under_concurrent_first_calls():
    """Parallel tool calls must not each build a client: the extra ones would be closed while in use."""
    import concurrent.futures
    built = []

    @llm.shared
    def make():
        time.sleep(0.05)  # widen the window in which a second caller could also build one
        built.append(object())
        return built[-1]

    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        got = list(pool.map(lambda _: make(), range(8)))
    assert len(built) == 1 and all(g is built[0] for g in got)


def test_a_reply_cut_off_at_the_output_limit_moves_to_the_next_model(monkeypatch):
    completions = _use_openrouter(monkeypatch, ["unused", "ok"], openrouter_fallback_models="gemini-3.5-flash")
    create = completions.create

    def cut_first(**kw):  # the first model stops at max_tokens mid-answer
        resp = create(**kw)
        if len(completions.calls) == 1:
            resp.choices[0].finish_reason = "length"
        return resp
    completions.create = cut_first
    assert llm.generate("Hi.").text == "ok"
    assert [c["model"] for c in completions.calls] == ["google/gemini-3.5-flash-lite", "google/gemini-3.5-flash"]
