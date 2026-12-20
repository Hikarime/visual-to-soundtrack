"""API and service tests. They need no running database or Gemini key: storage failures are
logged and ignored by design, and the RAG call is replaced with a stub."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import catalog, db, emotion_model, licensing, rag
from app.services.recommend import recommend


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def first_track() -> dict:
    return next(iter(catalog.tracks().values()))


def test_predict_by_track_id(client):
    tid = first_track()["track_id"]
    r = client.post("/api/predict", json={"track_ids": [tid]})
    assert r.status_code == 200
    p = r.json()["predictions"][0]
    assert p["track_id"] == tid
    assert -1 <= p["valence"] <= 1 and -1 <= p["arousal"] <= 1
    assert p["valence_1to9"] == pytest.approx(p["valence"] * 4 + 5, abs=0.01)


def test_predict_raw_features_order_does_not_matter(client):
    feats = first_track()["features"]
    a = client.post("/api/predict", json={"features": feats}).json()["predictions"][0]
    b = client.post("/api/predict", json={"features": dict(reversed(list(feats.items())))}).json()["predictions"][0]
    assert a == b


@pytest.mark.parametrize("body, status", [
    ({}, 422),                                   # neither field
    ({"track_ids": ["x"], "features": {}}, 422),  # both fields
    ({"track_ids": []}, 422),                     # empty list
    ({"track_ids": ["no_such_track"]}, 404),
])
def test_predict_rejects_bad_input(client, body, status):
    assert client.post("/api/predict", json=body).status_code == status


def test_predict_still_answers_when_database_is_down(client, monkeypatch):
    def broken():
        raise ConnectionError("database down")
    monkeypatch.setattr(db, "database", broken)
    r = client.post("/api/predict", json={"track_ids": [first_track()["track_id"]]})
    assert r.status_code == 200


def test_qa_returns_502_when_llm_unavailable(client, monkeypatch):
    def fail(q):
        raise rag.llm.LLMUnavailable("all models failed")
    monkeypatch.setattr(rag, "answer", fail)
    assert client.post("/api/qa", json={"question": "Is CC0 public domain?"}).status_code == 502


def test_predict_rejects_missing_features(client):
    feats = dict(list(first_track()["features"].items())[:80])
    r = client.post("/api/predict", json={"features": feats})
    assert r.status_code == 422 and "missing" in r.json()["detail"]


@pytest.mark.parametrize("license_code, use, allowed", [
    ("CC-BY-4.0", "commercial", True),
    ("CC0-1.0", "commercial", True),
    ("CC-BY-NC-4.0", "noncommercial", True),
    ("CC-BY-NC-4.0", "personal", True),
    ("CC-BY-NC-4.0", "commercial", False),
    ("CC-BY-SA-4.0", "personal", False),
    ("CC-BY-ND-4.0", "noncommercial", False),
])
def test_license_rules(license_code, use, allowed):
    assert licensing.check(license_code, use)["allowed"] is allowed


def _local_predict(ids):
    return emotion_model.predict([catalog.get(i)["features"] for i in ids])


def test_recommend_filters_by_license_and_sorts_by_distance():
    res = recommend(-0.4, -0.5, "commercial", _local_predict, k=5)
    recs = res["recommendations"]
    assert len(recs) == 5
    assert all(r["license"]["code"] != "CC-BY-NC-4.0" for r in recs)
    assert {e["license"] for e in res["excluded"]} == {"CC-BY-NC-4.0"}
    assert [r["distance"] for r in recs] == sorted(r["distance"] for r in recs)


def test_recommend_ranking_follows_the_predictions():
    """Swap two tracks' predictions: their positions in the ranking must swap too."""
    base = recommend(0.0, 0.0, "personal", _local_predict, k=50)["recommendations"]
    first, last = base[0]["track_id"], base[-1]["track_id"]

    def swapped(ids):
        preds = _local_predict(ids)
        i, j = ids.index(first), ids.index(last)
        preds[i], preds[j] = preds[j], preds[i]
        return preds

    after = recommend(0.0, 0.0, "personal", swapped, k=50)["recommendations"]
    assert after[0]["track_id"] == last and after[-1]["track_id"] == first


def test_qa_returns_answer_with_citations(client, monkeypatch):
    fake = {"answer": "NC forbids commercial use [1].", "insufficient_context": False, "model": "stub",
            "citations": [{"ref": 1, "title": "CC BY-NC 4.0 — Deed", "section": "Under the following terms:",
                           "url": "https://creativecommons.org/licenses/by-nc/4.0/"}],
            "retrieved": [{"ref": 1, "chunk_id": "by-nc-deed#2", "title": "CC BY-NC 4.0 — Deed",
                           "section": "Under the following terms:", "score": 0.8}]}
    monkeypatch.setattr(rag, "answer", lambda q: fake)
    r = client.post("/api/qa", json={"question": "Can I use NC music commercially?"})
    assert r.status_code == 200 and r.json()["citations"][0]["ref"] == 1


def test_qa_returns_503_when_knowledge_base_unavailable(client, monkeypatch):
    def fail(q):
        raise rag.RAGUnavailable("qdrant down")
    monkeypatch.setattr(rag, "answer", fail)
    assert client.post("/api/qa", json={"question": "Is CC0 public domain?"}).status_code == 503


def test_qa_validates_question(client):
    assert client.post("/api/qa", json={"question": "x"}).status_code == 422


def test_moods_vocabulary(client):
    out = client.get("/api/moods").json()
    assert len(out) == 22 and out["calm"] == {"valence": 0.35, "arousal": -0.6}


def test_same_target_noncommercial_keeps_bync_commercial_excludes_it():
    """Strict pairing: the same target and candidates, only the intended use differs."""
    target = (-0.36, -0.46)  # close to the BY-NC catalog tracks
    nc = recommend(*target, "noncommercial", _local_predict, k=5)
    com = recommend(*target, "commercial", _local_predict, k=5)
    assert any(r["license"]["code"] == "CC-BY-NC-4.0" for r in nc["recommendations"])
    assert all(r["license"]["code"] != "CC-BY-NC-4.0" for r in com["recommendations"])
    assert nc["excluded"] == [] and {e["license"] for e in com["excluded"]} == {"CC-BY-NC-4.0"}
    assert all("commercial" in e["reason"].lower() for e in com["excluded"])


def test_health_names_where_images_and_questions_are_sent(client, monkeypatch):
    import app.main as main
    from app.config import Settings

    # Settings also read exported environment variables: every key is given explicitly
    monkeypatch.setattr(main, "get_settings", lambda: Settings(_env_file=None, llm_provider="auto", deepseek_api_key="d",
                                                              openrouter_api_key="k", gemini_api_key="g"))
    h = client.get("/api/health").json()
    assert h["chat_provider"] == "DeepSeek API" and h["chat_model"] == "deepseek-flash"
    assert h["chat_fallbacks"] == ["Gemini API (gemini-3.5-flash-lite)"]  # named under the upload box too
    monkeypatch.setattr(main, "get_settings", lambda: Settings(_env_file=None, llm_provider="auto", deepseek_api_key="",
                                                              openrouter_api_key="k",
                                                              openrouter_model="anthropic/claude-sonnet-5.5"))
    h = client.get("/api/health").json()
    assert h["chat_provider"] == "OpenRouter" and h["chat_model"] == "anthropic/claude-sonnet-5.5"
    monkeypatch.setattr(main, "get_settings", lambda: Settings(_env_file=None, llm_provider="auto", deepseek_api_key="",
                                                              openrouter_api_key="",
                                                              gemini_model="gemini-3.5-flash-lite"))
    h = client.get("/api/health").json()
    assert h["chat_provider"] == "Gemini API" and h["chat_model"] == "gemini-3.5-flash-lite"


def test_ranking_follows_the_predictions_it_is_given():
    """Swap test in miniature (eval/swap_test.py runs it for every mood target): exchanging two tracks'
    predicted values exchanges their places and leaves the others where they were."""
    ids = list(catalog.tracks())
    preds = {t: {"valence": -0.9 + 0.05 * i, "arousal": -0.9 + 0.05 * i} for i, t in enumerate(ids)}
    rank = lambda p: [r["track_id"] for r in recommend(-0.9, -0.9, "personal", lambda tids: [p[t] for t in tids],
                                                       k=len(ids))["recommendations"]]
    base = rank(preds)
    a, b = base[0], base[-1]
    swapped = rank({**preds, a: preds[b], b: preds[a]})
    assert swapped[0] == b and swapped[-1] == a and swapped[1:-1] == base[1:-1]


class _AsyncProjects:
    """Just enough of the projects collection for the target endpoints."""

    def __init__(self, doc):
        self.doc = doc

    async def find_one(self, flt):
        return self.doc if flt["_id"] == self.doc["_id"] else None

    async def find_one_and_update(self, flt, update, return_document=None):
        if flt["_id"] != self.doc["_id"]:
            return None
        for key, value in update.get("$set", {}).items():
            node = self.doc
            *path, last = key.split(".")
            for part in path:
                node = node[part]
            node[last] = value
        for key in update.get("$unset", {}):
            self.doc.pop(key, None)
        return self.doc


def test_target_can_be_moved_on_the_map_and_reset(client, monkeypatch):
    import uuid
    from types import SimpleNamespace

    pid = str(uuid.uuid4())
    doc = {"_id": pid, "use": "personal", "intent": "", "recommendation": {"track_ids": ["mac_lithium"]},
           "video": {"track_id": "mac_lithium"},
           "analysis": {"image_target": {"valence": -0.4, "arousal": -0.5}, "intent_target": None,
                        "target": {"valence": -0.4, "arousal": -0.5}, "target_source": "image"}}
    monkeypatch.setattr(db, "database", lambda: SimpleNamespace(projects=_AsyncProjects(doc)))
    r = client.put(f"/api/projects/{pid}/target", json={"valence": 0.45, "arousal": -0.4})
    a = r.json()["analysis"]
    assert r.status_code == 200 and a["target"] == {"valence": 0.45, "arousal": -0.4} and a["target_source"] == "adjusted"
    assert a["image_target"] == {"valence": -0.4, "arousal": -0.5}  # the reading is kept
    assert "recommendation" not in r.json() and r.json()["video"]  # old matches go, the exported video stays
    for bad in ({"valence": True, "arousal": 0}, {"valence": -1.01, "arousal": 0}):
        assert client.put(f"/api/projects/{pid}/target", json=bad).status_code == 422
    edge = client.put(f"/api/projects/{pid}/target", json={"valence": -1, "arousal": 0.12345}).json()["analysis"]
    assert edge["target"] == {"valence": -1, "arousal": 0.123}
    edge = client.put(f"/api/projects/{pid}/target", json={"valence": 1, "arousal": 1}).json()["analysis"]
    assert edge["target"] == {"valence": 1, "arousal": 1}
    assert client.put(f"/api/projects/{pid}/target", json={"valence": 1.5, "arousal": 0}).status_code == 422
    a = client.delete(f"/api/projects/{pid}/target").json()["analysis"]
    assert a["target"] == {"valence": -0.4, "arousal": -0.5} and a["target_source"] == "image" and a["user_target"] is None
    assert client.put(f"/api/projects/{uuid.uuid4()}/target", json={"valence": 0, "arousal": 0}).status_code == 404



def test_reset_prefers_the_users_words_then_the_image_then_neutral():
    from app.api.projects import _reading

    words, image = {"valence": 0.5, "arousal": 0.2}, {"valence": -0.4, "arousal": -0.5}
    assert _reading({"intent_target": words, "image_target": image}) == (words, "intent")
    assert _reading({"intent_target": None, "image_target": image}) == (image, "image")
    assert _reading({}) == ({"valence": 0.0, "arousal": 0.0}, "neutral")
