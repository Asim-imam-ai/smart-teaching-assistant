from uuid import UUID
from sqlalchemy import ForeignKey, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, UUIDPrimaryKey

class QuestionSource(UUIDPrimaryKey, Base):
    __tablename__ = "question_sources"
    __table_args__ = (UniqueConstraint("question_id", "chunk_id", name="uq_question_chunk"),)
    question_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("questions.id", ondelete="CASCADE"), index=True)
    chunk_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("document_chunks.id"), index=True)
