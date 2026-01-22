import asyncio
import json
from pathlib import Path
import tempfile
from typing import Dict, List

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from bi_assistant.chat_bot_runner import run_chat_bot_agent as run_chat_bot_agent_bi
from ai_search.search_runner import run_search_agent, run_search_agent_with_image
from ai_search.visual_search import encode_image, analyze_image
from kb_chatbot.kb_extractor import extract_pdf_chunks
from kb_chatbot.kb_chatbot_agent import kb_store
from kb_chatbot.kb_chatbot_runner import run_kb_chatbot_agent
from events import EventEmitter
from research_agent.research_bot_runner import run_research_agent


class PromptRequest(BaseModel):
    prompt: str
    history: List[Dict[str, str]] = []


router = APIRouter()

def _error_payload(exc: Exception) -> dict:
    print(exc)
    return {"success": "false", "error": {"message": str(exc)}}


async def _safe_agent_call(coro):
    try:
        return {"success": "true", "data": await coro}
    except Exception as exc:
        return _error_payload(exc)


def _ensure_kb_populated():
    if not getattr(kb_store, "ids", None) or len(kb_store.ids) == 0:
        raise HTTPException(
            status_code=409,
            detail="Knowledge base is empty. Upload and index at least one PDF.",
        )


@router.get("/health")
async def health_check():
    return {
        "success": True,
        "data": {"status": "ok", "message": "Demo API service is running"},
    }


@router.post("/bi-chat-bot/ask", response_model=dict)
async def chat_bot_ask(payload: PromptRequest):
    return await _safe_agent_call(
        run_chat_bot_agent_bi(payload.prompt, payload.history)
    )


@router.post("/search-agent/query", response_model=dict)
async def search_agent_query(payload: PromptRequest):
    return await _safe_agent_call(run_search_agent(payload.prompt))


@router.post("/search-agent/upload")
async def search_agent_upload(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed.")
    try:
        base64_image = encode_image(file.file)
        result_text = analyze_image(base64_image, file.content_type)
        print("Image result_text", result_text)
        result = await run_search_agent_with_image(result_text)
        return {"success": "true", "data": result}
    except Exception as e:
        return _error_payload(e)


@router.post("/kb-chat-bot/upload")
async def kb_chat_bot_upload(file: UploadFile = File(...)):
    tmp_path = None
    try:
        data = await file.read()
        if not data.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is not a valid PDF (magic header missing).",
            )
        suffix = Path(file.filename or "").suffix or ".pdf"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(data)
            tmp_path = Path(tmp.name)

        chunks = extract_pdf_chunks(tmp_path)
        doc_id = Path(file.filename or tmp_path.name).stem
        ids = kb_store.add_pages(
            chunks,
            doc_id=doc_id,
            base_metadata={"filename": file.filename or tmp_path.name},
        )
        return {
            "success": "true",
            "data": {
                "chunks": chunks,
                "doc_id": doc_id,
                "pages_indexed": len(chunks),
                "chunks_indexed": len(ids),
                "ids": ids,
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        return {"success": "false", "error": {"message": str(e)}}
    finally:
        if tmp_path and tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass


@router.post("/kb-chat-bot/query", response_model=dict)
async def kb_chat_bot_query(payload: PromptRequest):
    _ensure_kb_populated()
    try:
        result = await run_kb_chatbot_agent(payload.prompt)
        return {"success": "true", "data": result}
    except Exception as exc:
        return _error_payload(exc)


@router.post("/kb-chat-bot/vector-search", response_model=dict)
async def kb_chat_bot_vector_search(payload: dict):
    _ensure_kb_populated()
    try:
        results = kb_store.search(payload["query"], k=payload.get("k", 5))
        formatted = [
            {
                "id": r["id"],
                "score": r["score"],
                "page": r["metadata"].get("page"),
                "chunk_index": r["metadata"].get("chunk_index"),
                "doc_id": r["metadata"].get("doc_id"),
                "text": r["text"],
            }
            for r in results
        ]
        return {"success": "true", "data": formatted}
    except Exception as exc:
        return _error_payload(exc)


def _format_sse_event(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


@router.post("/research-bot/stream")
async def research_bot_stream(payload: PromptRequest):
    emitter = EventEmitter()
    task = asyncio.create_task(run_research_agent(payload.prompt, emitter))

    async def event_generator():
        try:
            async for ev in emitter:
                yield _format_sse_event(
                    ev.get("event", "status"),
                    {"message": ev["message"]},
                )

            report = await task
        except asyncio.CancelledError:
            if not task.done():
                task.cancel()
            raise
        except Exception as exc:
            yield _format_sse_event("error", {"error": str(exc)})
            raise
        else:
            if report is not None:
                yield _format_sse_event("report", {"report": report})

    return StreamingResponse(event_generator(), media_type="text/event-stream")
