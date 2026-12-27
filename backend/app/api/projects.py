"""Projects: upload an image with an intent and intended use; the image is analysed immediately."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from pymongo import ReturnDocument

from app.config import get_settings
from app.services import db, image_analysis, licensing, llm, media

router = APIRouter(prefix="/api/projects", tags=["projects"])


def _project_dir(project_id: str) -> Path:
    try:
        uuid.UUID(project_id)
    except ValueError as e:
        raise HTTPException(404, "unknown project") from e
    return get_settings().media_dir / "projects" / project_id


@router.post("", summary="Create a project: upload an image and analyse its mood")
async def create_project(
    image: UploadFile = File(..., description="JPG, PNG or WebP, up to 10 MB"),
    intent: str = Form("", max_length=500, description="Optional: the mood or feeling you want"),
    use: str = Form("personal", description="personal, noncommercial or commercial"),
    image_credit: str = Form("", max_length=500, description="Optional: the image's own credit (creator, source, "
                             "license), written into the credits file of an exported video"),
) -> dict:
    """Stores the image (sent for analysis to the configured chat model: the DeepSeek API, OpenRouter or the
    Gemini API, as `/api/health` reports) and returns the target emotion."""
    if use not in licensing.USES:
        raise HTTPException(422, f"use must be one of {licensing.USES}")
    project_id = str(uuid.uuid4())
    folder = _project_dir(project_id)
    data = await image.read(media.MAX_IMAGE_BYTES + 1)  # never read more than the limit
    try:
        img_bytes, mime = await run_in_threadpool(media.save_image, data, folder / "image.jpg")
        analysis = await run_in_threadpool(image_analysis.analyze, img_bytes, mime, intent)
        doc = {"_id": project_id, "created_at": db.now(), "intent": intent, "use": use,
               "image": f"/api/projects/{project_id}/image", "image_credit": " ".join(image_credit.split()),
               "analysis": analysis}
        await db.database().projects.insert_one(doc)
    except Exception as e:  # no project was created, so its image is not kept either
        shutil.rmtree(folder, ignore_errors=True)
        if isinstance(e, media.MediaError):
            raise HTTPException(422, str(e)) from e
        if isinstance(e, llm.LLMUnavailable):
            raise HTTPException(502, str(e) if isinstance(e, llm.KeyProblem) else f"LLM unavailable: {e}") from e
        raise
    return _public(doc)


@router.get("", summary="List recent projects")
async def list_projects(limit: int = Query(20, ge=1, le=100)) -> list[dict]:
    cursor = db.database().projects.find({}, sort=[("created_at", -1)], limit=limit)
    return [_public(d) async for d in cursor]


@router.get("/{project_id}", summary="Get a project with its analysis, recommendations and video")
async def get_project(project_id: str) -> dict:
    _project_dir(project_id)
    doc = await db.database().projects.find_one({"_id": project_id})
    if doc is None:
        raise HTTPException(404, "unknown project")
    return _public(doc)


class TargetRequest(BaseModel):
    valence: float = Field(ge=-1, le=1, strict=True, description="negative -> positive", examples=[0.45])
    arousal: float = Field(ge=-1, le=1, strict=True, description="calm -> energetic", examples=[-0.4])


def _reading(analysis: dict) -> tuple[dict, str]:
    """The target read from the user's words or the image, as at creation."""
    if analysis.get("intent_target"):
        return analysis["intent_target"], "intent"
    if analysis.get("image_target"):
        return analysis["image_target"], "image"
    return {"valence": 0.0, "arousal": 0.0}, "neutral"


@router.put("/{project_id}/target", summary="Move the project's target emotion (adjusted on the emotion map)")
async def set_target(project_id: str, req: TargetRequest) -> dict:
    """The next recommendation uses this target. The saved recommendation, made for the previous target, is
    cleared (an exported video is kept). The reading from the image and words is kept, so the adjustment can be
    undone (DELETE)."""
    target = {"valence": round(req.valence, 3), "arousal": round(req.arousal, 3)}
    return await _update_target(project_id, target, "adjusted", user_target=target)


@router.delete("/{project_id}/target", summary="Restore the original target, read from the user's words or the image")
async def reset_target(project_id: str) -> dict:
    doc = await _project(project_id)
    target, source = _reading(doc.get("analysis", {}))
    return await _update_target(project_id, target, source, user_target=None)


async def _project(project_id: str) -> dict:
    _project_dir(project_id)
    doc = await db.database().projects.find_one({"_id": project_id})
    if doc is None:
        raise HTTPException(404, "unknown project")
    return doc


async def _update_target(project_id: str, target: dict, source: str, user_target: dict | None) -> dict:
    _project_dir(project_id)
    doc = await db.database().projects.find_one_and_update(
        {"_id": project_id},
        {"$set": {"analysis.target": target, "analysis.target_source": source, "analysis.user_target": user_target},
         "$unset": {"recommendation": ""}},  # matches found for another target no longer apply
        return_document=ReturnDocument.AFTER)
    if doc is None:
        raise HTTPException(404, "unknown project")
    return _public(doc)


@router.get("/{project_id}/image", summary="The project's image")
async def project_image(project_id: str) -> FileResponse:
    path = _project_dir(project_id) / "image.jpg"
    if not path.is_file():
        raise HTTPException(404, "image missing")
    return FileResponse(path, media_type="image/jpeg")


@router.get("/{project_id}/files/{name}", summary="Download the rendered video or attribution file")
async def project_file(project_id: str, name: str) -> FileResponse:
    if name not in {"video.mp4", "attribution.txt"}:
        raise HTTPException(404, "unknown file")
    video = (await _project(project_id)).get("video") or {}
    files = media.export_files(_project_dir(project_id), video.get("export_id"))
    path = files[0] if name == "video.mp4" else files[1]
    if not video or not path.is_file():
        raise HTTPException(404, "file not created yet")
    media_type = "video/mp4" if name.endswith(".mp4") else "text/plain; charset=utf-8"
    return FileResponse(path, media_type=media_type, filename=name)


def _public(doc: dict) -> dict:
    out = {k: v for k, v in doc.items() if k != "_id"}
    out["project_id"] = doc["_id"]
    return out
