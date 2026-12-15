"""Music catalog loaded from catalog/catalog.json (metadata, license and precomputed features)."""

from __future__ import annotations

import json
from functools import lru_cache

from app.config import get_settings


@lru_cache
def tracks() -> dict[str, dict]:
    path = get_settings().catalog_path
    if not path.exists():
        return {}
    items = json.loads(path.read_text(encoding="utf-8"))["tracks"]
    return {t["track_id"]: t for t in items}


def get(track_id: str) -> dict | None:
    return tracks().get(track_id)


def public(track: dict) -> dict:
    """Track metadata without the feature vector."""
    return {k: v for k, v in track.items() if k != "features"}
