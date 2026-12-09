from uuid import UUID
from sqlalchemy import ForeignKey, Integer, JSON, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, Timestamps, UUIDPrimaryKey

class Assessment(UUIDPrimaryKey, Timestamps, Base):
    __tablename__ = "assessments"
    owner_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True)
    organization_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("organizations.id"), nullable=True, index=True)
    course_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), nullable=True)
    topic_submission_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("topic_submissions.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(160))
    subject: Mapped[str] = mapped_column(String(100))
    grade_level: Mapped[str] = mapped_column(String(20))
    topics: Mapped[list] = mapped_column(JSON)
    mcq_count: Mapped[int] = mapped_column(Integer)
    mode: Mapped[str] = mapped_column(String(20), default="general_knowledge")
    model_id: Mapped[str] = mapped_column(String(100))
    prompt_version: Mapped[str] = mapped_column(String(30), default="v1")
    source_document_ids: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(25), default="completed")
