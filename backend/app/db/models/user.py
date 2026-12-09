from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import PlatformRole, RecordStatus
from app.db.base import Base, Timestamps, UUIDPrimaryKey


class User(UUIDPrimaryKey, Timestamps, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(512), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    platform_role: Mapped[str] = mapped_column(String(20), default=PlatformRole.USER, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=RecordStatus.ACTIVE, nullable=False)
