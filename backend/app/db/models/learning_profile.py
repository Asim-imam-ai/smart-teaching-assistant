from uuid import UUID
from sqlalchemy import ForeignKey, JSON, String, Uuid, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, Timestamps, UUIDPrimaryKey

class LearningProfile(UUIDPrimaryKey, Timestamps, Base):
    __tablename__ = "learning_profiles"
    __table_args__ = (UniqueConstraint("student_id", name="uq_profile_student"),)
    student_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True)
    preferred_language: Mapped[str] = mapped_column(String(12), default="en")
    objectives: Mapped[list] = mapped_column(JSON, default=list)
    settings: Mapped[dict] = mapped_column(JSON, default=dict)
