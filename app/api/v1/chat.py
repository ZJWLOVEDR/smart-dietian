from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.agent.personal_chief import personal_chief
from app.models.schemas import ChatRequest
from app.models.session import get_session, rename_session, touch_session

router = APIRouter()


@router.post("/chat/stream")
async def chat_endpoint(request: ChatRequest):
    """Stream a recipe response as UTF-8 text chunks."""
    session = get_session(request.thread_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.name == "新对话" and request.message:
        rename_session(request.thread_id, request.message)
    touch_session(request.thread_id)
    return StreamingResponse(
        personal_chief.search_recipes(
            request.message, request.image_url, request.thread_id
        ),
        media_type="text/plain; charset=utf-8",
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.get("/chat/messages")
async def get_chat_messages(thread_id: str):
    if get_session(thread_id) is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"messages": await personal_chief.get_messages(thread_id)}


@router.delete("/chat/messages")
async def clear_chat_messages(thread_id: str):
    if get_session(thread_id) is None:
        raise HTTPException(status_code=404, detail="Session not found")
    await personal_chief.clear_messages(thread_id)
    return {"success": True}
