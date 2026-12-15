"""MongoDB access (PyMongo async API)."""

from __future__ import annotations

from datetime import UTC, datetime

from pymongo import AsyncMongoClient

from app.config import get_settings

_client: AsyncMongoClient | None = None


def database():
    global _client
    if _client is None:
        _client = AsyncMongoClient(get_settings().mongo_url, serverSelectionTimeoutMS=3000)
    return _client[get_settings().mongo_db]


async def close() -> None:
    global _client
    if _client is not None:
        await _client.close()
        _client = None


def now() -> datetime:
    return datetime.now(UTC)
