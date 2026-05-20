from datetime import datetime
from typing import List

from pydantic import (BaseModel,ConfigDict,Field)


# ==========================================
# Chat Request Schema
# ==========================================

class ChatRequestSchema(BaseModel):
    """
    Schema for user chat request.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    query: str = Field(
        ...,
        min_length=2,
        max_length=5000,
        description="User question/query"
    )


# ==========================================
# Chat Response Schema
# ==========================================

class ChatResponseSchema(BaseModel):
    """
    Schema for chat response.
    """

    answer: str = Field(
        ...,
        description="Generated AI answer"
    )

    sources: List[str] = Field(
        default_factory=list,
        description="List of source documents"
    )


# ==========================================
# Chat History Item Schema
# ==========================================

class ChatHistoryItemSchema(BaseModel):
    """
    Schema for a single chat history item.
    """

    id: str = Field(
        ...,
        description="Chat history document ID"
    )

    query: str = Field(
        ...,
        description="User query"
    )

    response: str = Field(
        ...,
        description="AI generated response"
    )

    sources: List[str] = Field(
        default_factory=list,
        description="Referenced document sources"
    )

    created_at: datetime = Field(
        ...,
        description="Chat creation timestamp"
    )


# ==========================================
# Chat History Response Schema
# ==========================================

class ChatHistoryResponseSchema(BaseModel):
    """
    Schema for chat history response.
    """

    message: str

    history: List[ChatHistoryItemSchema]