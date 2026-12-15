"""RAG answer logic with the external services (Gemini, Qdrant) replaced at their boundaries."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.services import llm, rag

PASSAGES = [
    {"chunk_id": f"doc#{i}", "title": f"Doc {i}", "section": f"Section {i}", "url": f"https://example.org/{i}",
     "text": f"passage {i}", "score": 0.9 - i / 10}
    for i in range(1, 6)
]


def _fake_generate(answer_text, cited, insufficient=False):
    parsed = rag._Answer(answer=answer_text, cited_passages=cited, insufficient_context=insufficient)
    return lambda prompt, config: SimpleNamespace(parsed=parsed, model_version="stub-model")


@pytest.fixture(autouse=True)
def _retrieval(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda q, k=rag.TOP_K: PASSAGES)


def test_answer_cites_retrieved_passages(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("NC forbids commercial use [2]. Credit is needed [1].", [1, 2]))
    out = rag.answer("Can I use NC music commercially?")
    assert [c["ref"] for c in out["citations"]] == [1, 2]
    assert out["citations"][1]["url"] == "https://example.org/2"
    assert len(out["retrieved"]) == 5 and out["model"] == "stub-model"


def test_invalid_reference_is_removed_from_text_and_citations(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("Allowed [1] but see [99].", [1, 99]))
    out = rag.answer("question?")
    assert "[99]" not in out["answer"]
    assert [c["ref"] for c in out["citations"]] == [1]


def test_app_rules_reference_is_kept(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("The app will not export it [APP RULES].", []))
    out = rag.answer("Can the app export BY-SA?")
    assert "[APP RULES]" in out["answer"] and out["citations"] == []


def test_answer_without_valid_evidence_is_marked_insufficient(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("Commercial use is allowed [42].", [42]))
    out = rag.answer("Can I use it commercially?")
    assert out["citations"] == [] and out["insufficient_context"] is True


def test_mixed_answer_with_only_invalid_license_refs_is_insufficient(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("Commercial use is allowed [99]. The app exports it [APP RULES].", [99]))
    assert rag.answer("Can I use it commercially?")["insufficient_context"] is True


def test_query_failure_becomes_rag_unavailable(monkeypatch):
    monkeypatch.undo()  # use the real retrieve() for this test
    monkeypatch.setattr(rag, "_ready", True)
    monkeypatch.setattr(llm, "embed", lambda texts, task_type=None: [[0.0] * 768])
    class Down:
        def query_points(self, *a, **k):
            raise ConnectionError("qdrant down")
    monkeypatch.setattr(rag, "qdrant", lambda: Down())
    monkeypatch.setattr(rag, "collection_name", lambda: "x")
    with pytest.raises(rag.RAGUnavailable):
        rag.retrieve("question?")
    assert rag._ready is False


def test_old_collection_cleanup_is_strict(monkeypatch):
    deleted = []
    names = ["cc_licenses", "cc_licenses_0123456789ab", "cc_licenses_backup", "cc_licenses_test", "cc_licenses_adeb543a3e5d"]
    client = SimpleNamespace(
        get_collections=lambda: SimpleNamespace(collections=[SimpleNamespace(name=n) for n in names]),
        delete_collection=lambda n: deleted.append(n),
    )
    rag._drop_old_collections(client, "cc_licenses_adeb543a3e5d")
    assert deleted == ["cc_licenses", "cc_licenses_0123456789ab"]


def test_insufficient_context_is_reported(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("The passages do not cover this.", [], insufficient=True))
    assert rag.answer("What is the capital of France?")["insufficient_context"] is True


def test_empty_model_output_raises_llm_unavailable(monkeypatch):
    monkeypatch.setattr(llm, "generate", lambda p, c: SimpleNamespace(parsed=None, model_version="stub"))
    with pytest.raises(llm.LLMUnavailable):
        rag.answer("question?")
