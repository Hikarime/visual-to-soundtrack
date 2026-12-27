"""Chat provider switch: the OpenRouter path returns what callers read from a Gemini response."""

import time
from types import SimpleNamespace

import httpx
import httpx2
import openai
import pytest
from google.genai import errors, types
from pydantic import BaseModel

from app.config import Settings
from app.services import agent, image_analysis, llm, rag

PROVIDER_ENV = ("LLM_PROVIDER", "GEMINI_MODEL", "GEMINI_FALLBACK_MODELS", "OPENROUTER_API_KEY", "OPENROUTER_BASE_URL",
                "OPENROUTER_MODEL", "OPENROUTER_FALLBACK_MODELS", "DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL",
                "DEEPSEEK_MODEL", "DEEPSEEK_FALLBACK_MODELS")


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
    assert sent["max_tokens"] == llm.CHAT_MAX_TOKENS  # caps the credit held per in-flight request
    schema = sent["response_format"]["json_schema"]["schema"]
    assert schema["additionalProperties"] is False and schema["required"] == ["word", "weight"]
    system, user = sent["messages"]
    assert system == {"role": "system", "content": "Be brief."}
    assert user["content"][0]["image_url"]["url"].startswith("data:image/png;base64,")
    assert user["content"][1] == {"type": "text", "text": "Pick a mood."}


def test_json_that_does_not_match_the_schema_moves_to_the_next_model(monkeypatch):
    calls = _use_openrouter(monkeypatch, ['{"word": "calm"}', '{"word": "calm", "weight": 0.4}'],
                            openrouter_fallback_models="gemini-3.5-flash")
    resp = llm.generate("Pick.", types.GenerateContentConfig(response_mime_type="application/json",
                                                             response_schema=Pick))
    assert resp.parsed == Pick(word="calm", weight=0.4)
    assert [c["model"] for c in calls.calls] == ["google/gemini-3.5-flash-lite", "google/gemini-3.5-flash"]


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
    assert model.request_timeout == llm.AGENT_TIMEOUT_S


def test_agent_reports_a_missing_openrouter_key(monkeypatch):
    monkeypatch.setattr(agent, "get_settings", lambda: _settings(openrouter_api_key=""))
    with pytest.raises(llm.LLMUnavailable):
        agent._chat_model("gemini-3.5-flash-lite")


def test_a_refused_key_is_named_instead_of_reported_as_a_busy_model(monkeypatch):
    _use_openrouter(monkeypatch, [_error(openai.AuthenticationError, 401)] * 3)
    with pytest.raises(llm.KeyProblem, match="refused OPENROUTER_API_KEY"):
        llm.generate("Hi.")


def test_a_wrong_gemini_key_is_recognised(monkeypatch):
    body = {"error": {"code": 400, "message": "API key not valid.", "status": "INVALID_ARGUMENT",
                      "details": [{"reason": "API_KEY_INVALID"}]}}
    assert llm.refused_key(errors.ClientError(400, body)) == "GEMINI_API_KEY"
    assert llm.refused_key(errors.ClientError(400, {"error": {"code": 400, "message": "bad image"}})) is None
    assert llm.refused_key(errors.ClientError(429, {"error": {"code": 429, "message": "quota"}})) is None
    disabled = {"error": {"code": 403, "message": "Generative Language API is disabled", "status": "PERMISSION_DENIED"}}
    assert llm.refused_key(errors.ClientError(403, disabled)) is None  # a new key would not help
    for code, reason in ((400, "API_KEY_INVALID"), (403, "API_KEY_SERVICE_BLOCKED")):
        body = {"error": {"code": code, "message": "Request refused.", "details": [{"reason": reason}]}}
        assert llm.refused_key(errors.ClientError(code, body)) == "GEMINI_API_KEY"
    blocked = {"error": {"code": 403, "message": "Your API key was reported as leaked.", "status": "PERMISSION_DENIED"}}
    try:
        raise RuntimeError("agent client error") from errors.ClientError(403, blocked)
    except RuntimeError as wrapped:
        assert llm.refused_key(wrapped) == "GEMINI_API_KEY"


def test_a_malformed_key_is_reported_without_repeating_it():
    for bad in ("SECRET\nVALUE", "SECRET\u201d"):
        with pytest.raises(llm.KeyProblem, match="GEMINI_API_KEY") as e:
            llm.require_key(_settings(gemini_api_key=bad), "gemini")
        assert "SECRET" not in str(e.value)


def test_a_missing_deepseek_key_falls_back_to_gemini(monkeypatch):
    s = _settings(llm_provider="deepseek", gemini_api_key="g", openrouter_api_key="")
    monkeypatch.setattr(llm, "get_settings", lambda: s)
    llm.deepseek_client.cache_clear()
    reply = SimpleNamespace(text="ok", parsed=None)
    monkeypatch.setattr(llm, "client", lambda: SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw: reply)))
    assert llm.generate("Hi.").text == "ok"


@pytest.mark.parametrize("kw, missing", [
    (dict(llm_provider="auto"), ["GEMINI_API_KEY"]),
    (dict(llm_provider="auto", gemini_api_key="  "), ["GEMINI_API_KEY"]),
    (dict(llm_provider="auto", gemini_api_key="g"), []),
    (dict(llm_provider="auto", deepseek_api_key="d"), ["GEMINI_API_KEY"]),
    (dict(llm_provider="deepseek", gemini_api_key="g"), ["DEEPSEEK_API_KEY"]),
])
def test_missing_keys_name_what_the_person_must_fill_in(kw, missing):
    assert _settings(**{"openrouter_api_key": "", **kw}).missing_keys == missing


def test_agent_names_a_missing_key(monkeypatch):
    s = _settings(llm_provider="gemini", openrouter_api_key="")
    monkeypatch.setattr(agent, "get_settings", lambda: s)
    with pytest.raises(llm.KeyProblem, match="GEMINI_API_KEY is empty"):
        agent.run("Hi there", None)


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


def test_auto_provider_prefers_deepseek_then_openrouter_then_gemini():
    both = Settings(_env_file=None, deepseek_api_key="d", openrouter_api_key="k", gemini_api_key="g")
    # DeepSeek's fallback is another vendor: the Gemini API, whose key the app needs anyway
    assert both.provider == "deepseek" and both.chat_models == ["deepseek-flash", "gemini-3.5-flash-lite"]
    assert [both.provider_of(m) for m in both.chat_models] == ["deepseek", "gemini"]
    assert both.provider_model("deepseek-flash") == "deepseek-flash"
    assert Settings(_env_file=None, llm_provider="openrouter", deepseek_api_key="d", openrouter_api_key="k"
                    ).provider == "openrouter"
    assert Settings(_env_file=None, openrouter_api_key="k").provider == "openrouter"
    assert Settings(_env_file=None, openrouter_api_key="k").chat_models[0] == "anthropic/claude-sonnet-5.5"
    free = Settings(_env_file=None)
    assert free.provider == "gemini" and free.chat_models[0] == "gemini-3.5-flash-lite"
    # .env copied from .env.example with only the Gemini key filled in: the other keys are empty
    assert Settings(_env_file=None, gemini_api_key="g", deepseek_api_key="", openrouter_api_key="").provider == "gemini"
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


def _use_deepseek(monkeypatch, replies) -> FakeCompletions:
    completions = FakeCompletions(replies)
    monkeypatch.setattr(llm, "get_settings", lambda: Settings(_env_file=None, llm_provider="deepseek",
                                                              deepseek_api_key="d-key", gemini_api_key="g-key"))
    monkeypatch.setattr(llm, "deepseek_client", lambda: SimpleNamespace(chat=SimpleNamespace(completions=completions)))
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    return completions


def test_structured_answer_through_deepseek_names_json_and_the_schema_in_the_prompt(monkeypatch):
    """DeepSeek's JSON mode takes no schema: the system prompt carries it, thinking mode is off."""
    calls = _use_deepseek(monkeypatch, ['{"word": "calm", "weight": 0.8}'])
    resp = llm.generate(
        [types.Part.from_bytes(data=b"\x89PNG", mime_type="image/png"), "Pick a mood."],
        types.GenerateContentConfig(system_instruction="Be brief.", response_mime_type="application/json",
                                    response_schema=Pick, temperature=0.2),
    )
    assert resp.parsed == Pick(word="calm", weight=0.8)
    sent = calls.calls[0]
    assert sent["model"] == "deepseek-flash" and sent["temperature"] == 0.2
    assert sent["response_format"] == {"type": "json_object"}
    assert sent["extra_body"] == {"thinking": {"type": "disabled"}}
    system, user = sent["messages"]
    assert system["content"].startswith("Be brief.") and "JSON" in system["content"]
    assert '"required": ["word", "weight"]' in system["content"]
    assert user["content"][0]["image_url"]["url"].startswith("data:image/png;base64,")


def test_a_blank_deepseek_json_reply_is_retried(monkeypatch):
    """DeepSeek replaces invalid JSON with spaces: a blank reply is retried like an empty one."""
    calls = _use_deepseek(monkeypatch, ["   ", '{"word": "calm", "weight": 0.5}'])
    resp = llm.generate("Pick.", types.GenerateContentConfig(response_mime_type="application/json",
                                                             response_schema=Pick))
    assert resp.parsed == Pick(word="calm", weight=0.5) and len(calls.calls) == 2


def test_agent_model_on_deepseek_turns_thinking_off(monkeypatch):
    monkeypatch.setattr(agent, "get_settings", lambda: Settings(_env_file=None, llm_provider="deepseek",
                                                                deepseek_api_key="d-key"))
    model = agent._chat_model("deepseek-flash")
    assert model.model_name == "deepseek-flash" and model.temperature == 0.2
    assert model.extra_body == {"thinking": {"type": "disabled"}}
    assert str(model.openai_api_base).startswith("https://api.deepseek.com")


def test_deepseek_json_mode_without_a_schema_still_names_json(monkeypatch):
    """DeepSeek's JSON mode requires the word JSON in the prompt, also when the caller gives no schema."""
    calls = _use_deepseek(monkeypatch, ['{"ok": true}'])
    llm.generate("Answer.", types.GenerateContentConfig(response_mime_type="application/json"))
    sent = calls.calls[0]
    assert sent["response_format"] == {"type": "json_object"}
    assert sent["messages"][0] == {"role": "system", "content": "Reply with one JSON object only."}


def test_deepseek_falls_back_to_the_gemini_api(monkeypatch):
    """A DeepSeek outage (5xx after the retries) moves the same request to Gemini Flash-Lite on the Gemini API."""
    calls = _use_deepseek(monkeypatch, [_error(openai.InternalServerError, 503)] * 3)
    gemini_calls = []

    def generate_content(model, contents, config):
        gemini_calls.append(model)
        return SimpleNamespace(text="calm", parsed=None, model_version=model)
    monkeypatch.setattr(llm, "client", lambda: SimpleNamespace(models=SimpleNamespace(generate_content=generate_content)))
    resp = llm.generate("Pick a mood.")
    assert [c["model"] for c in calls.calls] == ["deepseek-flash"] * 3
    assert gemini_calls == ["gemini-3.5-flash-lite"] and resp.model_version == "gemini-3.5-flash-lite"


def test_agent_fallback_from_deepseek_uses_the_gemini_api(monkeypatch):
    from langchain_google_genai import ChatGoogleGenerativeAI
    monkeypatch.setattr(agent, "get_settings", lambda: Settings(_env_file=None, llm_provider="deepseek",
                                                                deepseek_api_key="d-key", gemini_api_key="g-key"))
    assert isinstance(agent._chat_model("gemini-3.5-flash-lite"), ChatGoogleGenerativeAI)


def test_gemini_fallback_of_deepseek_needs_the_gemini_key():
    """Health and routing never offer a fallback that cannot run; the primary model is never rerouted."""
    no_key = Settings(_env_file=None, deepseek_api_key="d", gemini_api_key="")
    assert no_key.chat_models == ["deepseek-flash"]
    odd = Settings(_env_file=None, deepseek_api_key="d", gemini_api_key="g", deepseek_model="gemini-x")
    assert odd.provider_of("gemini-x") == "deepseek"


def _hanging_server():
    """A local server that accepts connections and never answers."""
    import socket
    server = socket.create_server(("127.0.0.1", 0), backlog=16)
    return server, f"http://127.0.0.1:{server.getsockname()[1]}"


def test_a_hanging_gemini_request_times_out_and_the_next_model_is_tried(monkeypatch):
    from google import genai
    server, url = _hanging_server()
    with server:
        hanging = genai.Client(api_key="test", http_options=types.HttpOptions(
            base_url=url, timeout=200, client_args={"trust_env": False}))  # never through a proxy
        tried = []

        class Models:
            def generate_content(self, model, **kw):
                tried.append(model)
                if model == "gemini-3.5-flash-lite":
                    return hanging.models.generate_content(model=model, **kw)
                return SimpleNamespace(text="ok", parsed=None, model_version=model)

        monkeypatch.setattr(llm, "get_settings", lambda: _settings(
            llm_provider="gemini", gemini_api_key="g", gemini_model="gemini-3.5-flash-lite",
            gemini_fallback_models="gemini-3.1-flash-lite"))
        monkeypatch.setattr(llm, "client", lambda: SimpleNamespace(models=Models()))
        monkeypatch.setattr(llm.time, "sleep", lambda s: None)
        assert llm.generate("hi").model_version == "gemini-3.1-flash-lite"
        assert tried == ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]  # no second wait on the same model


@pytest.mark.parametrize("error", [httpx.ConnectError("refused"), httpx2.ReadTimeout("timed out")])
def test_a_lost_gemini_connection_is_reported_as_unavailable(monkeypatch, error):
    def fail(**kw):
        raise error
    monkeypatch.setattr(llm, "get_settings", lambda: _settings(llm_provider="gemini", gemini_api_key="g"))
    monkeypatch.setattr(llm, "client", lambda: SimpleNamespace(models=SimpleNamespace(embed_content=fail)))
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    with pytest.raises(llm.LLMUnavailable):
        llm.embed(["question"])


def test_an_unusable_structured_gemini_reply_goes_to_the_next_model(monkeypatch):
    class Shape(BaseModel):
        word: str

    tried = []

    def reply(model, contents, config):
        tried.append(model)
        parsed = None if len(tried) == 1 else Shape(word="calm")  # the SDK gives None for JSON it cannot parse
        return SimpleNamespace(text="{", parsed=parsed, model_version=model)

    monkeypatch.setattr(llm, "get_settings", lambda: _settings(
        llm_provider="gemini", gemini_api_key="g", gemini_model="first", gemini_fallback_models="second"))
    monkeypatch.setattr(llm, "client", lambda: SimpleNamespace(models=SimpleNamespace(generate_content=reply)))
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=Shape)
    assert llm.generate("hi", config).parsed.word == "calm" and tried == ["first", "second"]


def test_gemini_clients_have_a_request_timeout(monkeypatch):
    settings = _settings(llm_provider="gemini", gemini_api_key="g")
    monkeypatch.setattr(llm, "get_settings", lambda: settings)
    monkeypatch.setattr(agent, "get_settings", lambda: settings)
    llm.client.cache_clear()
    try:
        assert llm.client()._api_client._http_options.timeout == llm.CHAT_TIMEOUT_S * 1000
        assert agent._chat_model("gemini-3.5-flash-lite").timeout == llm.AGENT_TIMEOUT_S
    finally:
        llm.client.cache_clear()
