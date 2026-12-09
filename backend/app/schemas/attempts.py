from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, model_validator

class SubmittedAnswer(BaseModel):
    question_id: UUID
    selected_index: int | None = Field(default=None, ge=0, le=3)
    text_answer: str | None = Field(default=None, max_length=10000)

class AttemptSubmission(BaseModel):
    answers: list[SubmittedAnswer] = Field(min_length=1,max_length=24)

    @model_validator(mode="after")
    def unique_questions(self):
        if len({x.question_id for x in self.answers}) != len(self.answers):
            raise ValueError("Question IDs may not be repeated")
        return self

class AttemptCreated(BaseModel):
    id: UUID
    assessment_id: UUID
    status: str

class AttemptResult(BaseModel):
    id: UUID
    assessment_id: UUID
    status: str
    mcq_correct: int | None
    mcq_total: int | None
    submitted_at: datetime | None
    questions: list[dict]
