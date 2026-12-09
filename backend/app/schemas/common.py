from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class FromORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str


class AuditFields(FromORM):
    id: UUID
    created_at: datetime
