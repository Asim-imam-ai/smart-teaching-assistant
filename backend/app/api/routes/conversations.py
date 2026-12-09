from uuid import UUID
from fastapi import APIRouter, status
from app.api.dependencies import CurrentUser, DbSession
from app.schemas.conversations import ConversationCreate, ConversationView, ConversationDetail, MessageView
from app.services.conversation_service import ConversationService

router = APIRouter(prefix="/chat/conversations", tags=["conversations"])

@router.post("", response_model=ConversationView, status_code=status.HTTP_201_CREATED)
async def create_conversation(payload: ConversationCreate, db: DbSession, user: CurrentUser):
    return await ConversationService(db).create(user, payload)

@router.get("", response_model=list[ConversationView])
async def list_conversations(db: DbSession, user: CurrentUser):
    return await ConversationService(db).list(user)

@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(conversation_id: UUID, db: DbSession, user: CurrentUser):
    service = ConversationService(db)
    thread = await service.owned(user, conversation_id)
    messages = await service.messages(user, conversation_id)
    result = ConversationView.model_validate(thread).model_dump()
    return {**result, "messages": [MessageView.model_validate(m) for m in messages]}
