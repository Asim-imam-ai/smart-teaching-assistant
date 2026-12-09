from datetime import datetime
from uuid import UUID

from pydantic import ConfigDict, EmailStr, Field, field_validator

from app.schemas.common import FromORM


class UserRegister(FromORM):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    display_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=12, max_length=128)

    @field_validator("display_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("Display name must contain at least 2 characters")
        return value


class UserResponse(FromORM):
    id: UUID
    email: EmailStr
    display_name: str
    platform_role: str
    status: str
    created_at: datetime
