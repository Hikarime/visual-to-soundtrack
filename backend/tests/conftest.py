"""Keep unit tests away from real services: no Qdrant index changes and no MongoDB writes."""

from __future__ import annotations

import pytest

from app.services import db, rag


class _UnavailableDB:
    def __getattr__(self, name):
        raise ConnectionError("database disabled in tests")


@pytest.fixture(autouse=True, scope="session")
def _isolate_external_services():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(rag, "ensure_index", lambda *a, **k: 0)
        mp.setattr(db, "database", lambda: _UnavailableDB())
        yield
