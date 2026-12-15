"""Catalog endpoints: track metadata and audio preview."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import get_settings
from app.services import catalog

router = APIRouter(prefix="/api/tracks", tags=["catalog"])


@router.get("", summary="List catalog tracks with license information")
async def list_tracks() -> list[dict]:
    return [catalog.public(t) for t in catalog.tracks().values()]


@router.get("/{track_id}/audio", summary="Stream a track's audio file")
async def track_audio(track_id: str) -> FileResponse:
    """Full MP3. Clients play the analysed excerpt: `segment_start_s` for `segment_seconds` (track metadata)."""
    track = catalog.get(track_id)
    if track is None:
        raise HTTPException(404, "unknown track")
    path = get_settings().audio_dir / track["audio_file"]
    if not path.is_file():
        raise HTTPException(404, "audio file missing")
    return FileResponse(path, media_type="audio/mpeg")
