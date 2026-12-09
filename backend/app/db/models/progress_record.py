from uuid import UUID
from sqlalchemy import ForeignKey, Float, Integer, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, Timestamps, UUIDPrimaryKey

class ProgressRecord(UUIDPrimaryKey, Timestamps, Base):
    __tablename__ = "progress_records"
    __table_args__ = (UniqueConstraint("student_id", "course_id", "topic_key", name="uq_student_course_topic_progress"),)
    student_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True)
    course_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), nullable=True)
    topic_key: Mapped[str] = mapped_column(String(180))
    topic_title: Mapped[str] = mapped_column(String(180))
    answered: Mapped[int] = mapped_column(Integer, default=0)
    correct: Mapped[int] = mapped_column(Integer, default=0)
    mastery_score: Mapped[float] = mapped_column(Float, default=0.0)
