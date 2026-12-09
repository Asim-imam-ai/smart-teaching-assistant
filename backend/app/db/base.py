"""Shared SQLAlchemy declarative base and reusable database column mixins."""
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Uuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class UUIDPrimaryKey:
    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)


class CreatedAt:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Timestamps(CreatedAt):
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


# Import every mapped class into Alembic metadata, without importing routes/services.
from app.db.models import (  # noqa: E402,F401
    audit_event, auth_session, course, enrollment, membership,
    organization, topic_submission, user,
    document, document_chunk, ingestion_job, assessment, question, answer_key,
    question_source, assessment_attempt, student_answer,
    conversation, message, learning_profile, progress_record, approval,
)
