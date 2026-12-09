from uuid import UUID
from sqlalchemy import ForeignKey, Integer, JSON, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, UUIDPrimaryKey

class AnswerKey(UUIDPrimaryKey, Base):
    __tablename__ = "answer_keys"
    question_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("questions.id", ondelete="CASCADE"), unique=True, index=True)
    correct_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    model_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    marking_points: Mapped[list] = mapped_column(JSON, default=list)
