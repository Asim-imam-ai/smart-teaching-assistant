from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.core.constants import Difficulty
from app.schemas.common import FromORM


class TopicCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    subject: str = Field(min_length=2, max_length=100)
    grade_level: str = Field(min_length=1, max_length=20)
    topics: list[str] = Field(min_length=1, max_length=30)
    difficulty: Difficulty = Difficulty.MIXED
    language: str = Field(default="en", pattern=r"^[a-z]{2}(-[A-Z]{2})?$", max_length=12)
    mcq_count: int = Field(default=10, ge=5, le=20)
    organization_id: UUID | None = None
    course_id: UUID | None = None

    @field_validator("topics")
    @classmethod
    def normalize_topics(cls, topics: list[str]) -> list[str]:
        result: list[str] = []
        seen: set[str] = set()
        for raw in topics:
            topic = " ".join(raw.split())
            if not 2 <= len(topic) <= 180:
                raise ValueError("Each topic must have 2–180 characters")
            key = topic.casefold()
            if key not in seen:
                seen.add(key)
                result.append(topic)
        if not result:
            raise ValueError("At least one nonempty topic is required")
        return result


class TopicResponse(FromORM):
    id: UUID
    owner_id: UUID
    organization_id: UUID | None
    course_id: UUID | None
    title: str
    subject: str
    grade_level: str
    topics: list[str]
    difficulty: Difficulty
    language: str
    mcq_count: int
    status: str
    created_at: datetime
