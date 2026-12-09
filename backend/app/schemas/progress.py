from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

class ProgressView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    topic_title: str
    course_id: UUID | None
    answered: int
    correct: int
    mastery_score: float
    updated_at: datetime

class RecommendationView(BaseModel):
    topic: str
    reason: str
    difficulty: str
    priority: str

class LearningProfileUpdate(BaseModel):
    preferred_language: str = Field(default="en", pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    objectives: list[str] = Field(default_factory=list, max_length=10)

class LearningProfileView(BaseModel):
    student_id: UUID
    preferred_language: str
    objectives: list[str]
