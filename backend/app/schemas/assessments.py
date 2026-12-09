from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, model_validator
from app.schemas.common import FromORM

class AssessmentGenerateRequest(BaseModel):
    topic_submission_id: UUID
    document_ids: list[UUID] = Field(default_factory=list, max_length=10)
    mode: str = Field(default="general_knowledge", pattern="^(general_knowledge|document_grounded)$")

    @model_validator(mode="after")
    def validate_mode(self):
        if self.mode == "document_grounded" and not self.document_ids:
            raise ValueError("Grounded assessment requires selected document IDs")
        if self.mode == "general_knowledge" and self.document_ids:
            raise ValueError("Do not specify document IDs in general knowledge mode")
        return self

class QuestionView(BaseModel):
    id: UUID
    kind: str
    position: int
    question: str
    options: list[str] | None
    topic: str
    correct_index: int | None = None
    model_answer: str | None = None
    explanation: str | None = None
    marking_points: list[str] | None = None
    sources: list[dict] = Field(default_factory=list)

class AssessmentView(BaseModel):
    id: UUID
    title: str
    mode: str
    status: str
    questions: list[QuestionView]
    created_at: datetime

class AssessmentSummary(BaseModel):
    id: UUID
    title: str
    subject: str
    mode: str
    status: str
    mcq_count: int
    created_at: datetime
