from uuid import UUID
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from app.api.dependencies import CurrentUser, DbSession
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.conversation_service import ConversationService
from app.api.streaming import sse_event

router = APIRouter(prefix="/chat/conversations", tags=["chat"])

@router.post("/{conversation_id}/messages", response_model=ChatResponse)
async def respond(conversation_id: UUID, payload: ChatRequest,
                  request: Request, db: DbSession, user: CurrentUser):
    return await ConversationService(db).respond(user, conversation_id, payload,
        checkpointer=getattr(request.app.state, "agent_checkpointer", None))

@router.get("/{conversation_id}/stream")
async def replay_stream(conversation_id: UUID, db: DbSession, user: CurrentUser):
    # SSE replay of persisted messages. For token-level model streaming use POST SSE in Phase 4.
    messages = await ConversationService(db).messages(user, conversation_id)
    async def events():
        for msg in messages[-40:]:
            yield sse_event("message", {"id": str(msg.id), "role": msg.role,
                "content": msg.content, "sources": msg.sources}, str(msg.id))
        yield sse_event("done", {"conversation_id": str(conversation_id)})
    return StreamingResponse(events(), media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
