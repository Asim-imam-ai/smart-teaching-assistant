from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

class ConversationCreate(BaseModel):
    course_id: UUID | None = None
    title: str = Field(default="New conversation", min_length=1, max_length=160)

class ConversationView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    owner_id: UUID
    course_id: UUID | None
    title: str
    status: str
    created_at: datetime
    updated_at: datetime

class MessageView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    sources: list[dict]
    created_at: datetime

class ConversationDetail(ConversationView):
    messages: list[MessageView] = Field(default_factory=list)
