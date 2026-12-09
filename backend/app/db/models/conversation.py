from uuid import UUID
from sqlalchemy import ForeignKey, String, Uuid, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, Timestamps, UUIDPrimaryKey

class Conversation(UUIDPrimaryKey, Timestamps, Base):
    __tablename__ = "conversations"
    __table_args__ = (Index("ix_conversations_owner_updated", "owner_id", "updated_at"),)
    owner_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True)
    organization_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("organizations.id"), nullable=True)
    course_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(160), default="New conversation")
    status: Mapped[str] = mapped_column(String(20), default="active", index=True)
