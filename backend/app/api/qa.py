"""Question answering over the Creative Commons document collection (RAG)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool

from app.schemas import QARequest, QAResponse
from app.services import db, llm, rag

router = APIRouter(prefix="/api", tags=["question answering"])
log = logging.getLogger(__name__)


@router.post("/qa", response_model=QAResponse, summary="Ask a question about music licensing")
async def qa(req: QARequest) -> QAResponse:
    """Answer a Creative Commons licensing question from the official CC documents.

    The question is embedded, 5 passages are retrieved from Qdrant (when a license is named, from its
    own deed and legal code plus general guidance; otherwise the 5 most similar), and the chat model answers using only those passages (cited as [n]) and the app's labelled export rules.
    """
    try:
        result = await run_in_threadpool(rag.answer, req.question)
    except llm.LLMUnavailable as e:
        raise HTTPException(502, str(e) if isinstance(e, llm.KeyProblem) else f"LLM unavailable: {e}") from e
    except rag.RAGUnavailable as e:
        raise HTTPException(503, f"knowledge base unavailable: {e}") from e
    try:
        await db.database().qa_logs.insert_one({"created_at": db.now(), "question": req.question, **result})
    except Exception as e:
        log.warning("could not store QA log: %s", e)
    return QAResponse(**result)
