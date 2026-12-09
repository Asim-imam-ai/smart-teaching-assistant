from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import FromORM


class CourseCreate(BaseModel):
    organization_id: UUID
    title: str = Field(min_length=3, max_length=160)
    subject: str = Field(min_length=2, max_length=100)
    grade_level: str = Field(min_length=1, max_length=20)
    teacher_id: UUID | None = None


class CourseResponse(FromORM):
    id: UUID
    organization_id: UUID
    teacher_id: UUID
    title: str
    subject: str
    grade_level: str
    is_active: bool
    created_at: datetime


class EnrollmentCreate(BaseModel):
    student_id: UUID


class EnrollmentResponse(FromORM):
    id: UUID
    course_id: UUID
    student_id: UUID
    status: str
    created_at: datetime
