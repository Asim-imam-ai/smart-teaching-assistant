from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.core.constants import OrganizationRole
from app.schemas.common import FromORM


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=3, max_length=160)


class OrganizationResponse(FromORM):
    id: UUID
    name: str
    slug: str
    status: str
    created_at: datetime


class MemberAdd(BaseModel):
    user_id: UUID
    role: OrganizationRole


class MemberResponse(FromORM):
    id: UUID
    organization_id: UUID
    user_id: UUID
    role: OrganizationRole
    status: str
    created_at: datetime
