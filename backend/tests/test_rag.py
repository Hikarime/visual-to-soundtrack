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
    monkeypatch.setattr(rag, "retrieve", lambda q, k=rag.TOP_K, licenses=None: PASSAGES)


def test_answer_cites_retrieved_passages(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("NC forbids commercial use [2]. Credit is needed [1].", [1, 2]))
    out = rag.answer("Can I use NC music commercially?")
    assert [c["ref"] for c in out["citations"]] == [1, 2]
    assert out["citations"][1]["url"] == "https://example.org/2"
    assert len(out["retrieved"]) == 5 and out["model"] == "stub-model"
    assert out["retrieved"][0]["url"] == "https://example.org/1"  # the License assistant links each passage


def test_invalid_reference_is_removed_from_text_and_citations(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("Allowed [1] but see [99].", [1, 99]))
    out = rag.answer("question?")
    assert "[99]" not in out["answer"]
    assert [c["ref"] for c in out["citations"]] == [1]


def test_grouped_references_are_parsed_and_filtered(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("Credit is needed [1, 3]; see also [2, 99].", [1, 2, 3]))
    out = rag.answer("question?")
    assert out["answer"] == "Credit is needed [1, 3]; see also [2]."
    assert [c["ref"] for c in out["citations"]] == [1, 2, 3] and out["insufficient_context"] is False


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


@pytest.mark.parametrize("text, codes", [
    ("CC BY 4.0", {"CC-BY-4.0"}), ("CC-BY-NC-4.0", {"CC-BY-NC-4.0"}), ("Can I use CC BY-ND music?", {"CC-BY-ND-4.0"}),
    ("CC BY-SA vs CC BY", {"CC-BY-SA-4.0", "CC-BY-4.0"}), ("a CC0 track", {"CC0-1.0"}), ("What is fair use?", set()),
    ("CC BY-NC-SA 4.0", {"CC-BY-NC-4.0", "CC-BY-SA-4.0"}), ("CC BY-NC-ND", {"CC-BY-NC-4.0", "CC-BY-ND-4.0"}),
    ("Is CC BY safe for commercial use?", {"CC-BY-4.0"}), ("Can I use CC BY samples?", {"CC-BY-4.0"}),
    ("CC BY4.0", {"CC-BY-4.0"}), ("CC BY-NC4.0", {"CC-BY-NC-4.0"}), ("CC-BY-NC-SA4.0", {"CC-BY-NC-4.0", "CC-BY-SA-4.0"}),
])
def test_detect_licenses(text, codes):
    assert rag.detect_licenses(text) == codes


def test_retrieve_filters_by_licence_but_keeps_general_documents(monkeypatch):
    monkeypatch.undo()  # the real retrieve()
    monkeypatch.setattr(rag, "_ready", True)
    monkeypatch.setattr(rag, "collection_name", lambda: "x")
    monkeypatch.setattr(llm, "embed", lambda texts, task_type=None: [[0.0] * 768])
    filters = []
    monkeypatch.setattr(rag, "_search", lambda vector, flt, limit: filters.append((flt, limit)) or [])
    rag.retrieve("conditions?", licenses={"CC-BY-4.0"})
    (own, k_own), (general, k_general) = filters
    assert own.must[0].match.any == ["CC-BY-4.0"] and k_own == rag.OWN_DOCS_K
    assert general.must[0].is_null.key == "license" and k_own + k_general == rag.TOP_K
    filters.clear()
    rag.retrieve("conditions?")
    assert filters == [(None, rag.TOP_K)]
    filters.clear()  # two licences share the licence slots evenly, so neither is crowded out
    rag.retrieve("BY vs BY-NC?", licenses={"CC-BY-4.0", "CC-BY-NC-4.0"})
    assert [(f.must[0].match.any, n) for f, n in filters[:2]] == [(["CC-BY-4.0"], 2), (["CC-BY-NC-4.0"], 2)]
    assert filters[2][1] == 1


def test_naming_all_five_licences_never_searches_with_a_limit_of_zero(monkeypatch):
    monkeypatch.undo()  # the real retrieve()
    monkeypatch.setattr(rag, "_ready", True)
    monkeypatch.setattr(llm, "embed", lambda texts, task_type=None: [[0.0] * 768])
    limits = []
    monkeypatch.setattr(rag, "_search", lambda vector, flt, limit: limits.append(limit) or [{"score": 1.0}] * limit)
    question = "Compare CC BY, CC BY-SA, CC BY-NC, CC BY-ND and CC0."
    codes = rag.detect_licenses(question)
    assert codes == set(rag.LICENSE_NAMES)
    assert len(rag.retrieve(question, licenses=codes)) == rag.TOP_K and limits == [1] * 5


def test_answer_reports_the_licence_it_searched(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("Credit is needed [1].", [1]))
    assert rag.answer("What does it require?", "CC-BY-NC-4.0")["licenses"] == ["CC-BY-NC-4.0"]
    assert rag.answer("What does CC BY require?")["licenses"] == ["CC-BY-4.0"]
    assert rag.answer("What does CC BY require?", "not-a-licence")["licenses"] == ["CC-BY-4.0"]


def test_compound_licence_answer_is_marked_insufficient(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("NC-SA needs credit [1].", [1]))
    out = rag.answer("What does CC BY-NC-SA require?")
    assert out["insufficient_context"] is True and out["licenses"] == ["CC-BY-NC-4.0", "CC-BY-SA-4.0"]


def test_uncited_answer_is_regenerated_once(monkeypatch):
    replies = iter([rag._Answer(answer="Yes, with credit.", cited_passages=[], insufficient_context=False),
                    rag._Answer(answer="Yes, with credit [1].", cited_passages=[1], insufficient_context=False)])
    calls = []
    monkeypatch.setattr(llm, "generate", lambda prompt, config: calls.append(prompt)
                        or SimpleNamespace(parsed=next(replies), model_version="stub"))
    out = rag.answer("What does CC BY require?")
    assert len(calls) == 2 and "REMINDER" in calls[1] and out["citation_retries"] == 1
    assert out["insufficient_context"] is False and [c["ref"] for c in out["citations"]] == [1]


def test_failed_citation_retry_keeps_first_answer(monkeypatch):
    calls = []

    def generate(prompt, config):
        calls.append(prompt)
        if len(calls) == 2:
            raise llm.LLMUnavailable("quota")
        return SimpleNamespace(parsed=rag._Answer(answer="Yes, with credit.", cited_passages=[],
                                                  insufficient_context=False), model_version="stub")
    monkeypatch.setattr(llm, "generate", generate)
    out = rag.answer("What does CC BY require?")
    assert len(calls) == 2 and out["answer"] == "Yes, with credit." and out["insufficient_context"] is True
    assert out["citation_retries"] == 1  # the failed retry is still counted


def test_mixed_marker_with_app_rules_counts_as_a_citation(monkeypatch):
    monkeypatch.setattr(llm, "generate", _fake_generate("Credit is needed [2, APP RULES].", [2]))
    out = rag.answer("What does CC BY require?")
    assert [c["ref"] for c in out["citations"]] == [2] and "[2] [APP RULES]" in out["answer"]
    assert out["insufficient_context"] is False


def test_index_is_retried_in_the_background_until_it_loads(monkeypatch):
    calls = []

    def flaky(attempts=10, wait_s=3.0):
        calls.append(attempts)
        if len(calls) < 3:
            raise rag.RAGUnavailable("Qdrant not available")
        return 245

    monkeypatch.setattr(rag, "ensure_index", flaky)
    rag.retry_index_in_background(interval_s=0.01).join(timeout=5)
    assert calls == [1, 1, 1]
