"""Agent endpoint: one user request -> the agent plans tool calls -> answer, trace and results."""

from __future__ import annotations

import logging
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from app.services import agent, db

router = APIRouter(prefix="/api", tags=["agent"])
log = logging.getLogger(__name__)


class AgentRequest(BaseModel):
    model_config = {"json_schema_extra": {"examples": [
        {"message": "Find a calm, melancholic soundtrack for my photo. It may be published publicly."}]}}

    message: str = Field(min_length=2, max_length=1000)
    project_id: str | None = Field(default=None, description="Project created via POST /api/projects")
    image_rights_confirmed: bool = Field(default=False, description="The user confirms they may use the image; "
                                         "create_video refuses without it")


@router.post("/agent", summary="Ask the soundtrack agent")
async def ask_agent(req: AgentRequest) -> dict:
    """The agent decides which tools to use: **recommend_music** (calls the prediction API),
    **search_license_knowledge** (RAG), **save_project** and **create_video** (actions).
    Returns the reply, the tool-call trace, and any recommendations or video produced."""
    project = None
    if req.project_id:
        project = await db.database().projects.find_one({"_id": req.project_id})
        if project is None:
            raise HTTPException(404, "unknown project")
    try:
        result = await run_in_threadpool(agent.run, req.message, project, req.image_rights_confirmed)
    except RuntimeError as e:
        raise HTTPException(502, str(e)[:500]) from e
    run_id = str(uuid.uuid4())
    record = {"_id": run_id, "created_at": db.now(), "project_id": req.project_id, "message": req.message,
              "reply": result["reply"], "trace": result["trace"], "model": result["model"]}
    try:
        await db.database().agent_runs.insert_one(record)
    except Exception as e:
        log.warning("could not store agent run: %s", e)
    return {"run_id": run_id, **result}
