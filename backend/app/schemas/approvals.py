from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

class ApprovalCreate(BaseModel):
    assessment_id: UUID

class ApprovalDecision(BaseModel):
    comment: str | None = Field(default=None, max_length=2000)

class ApprovalView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    assessment_id: UUID
    course_id: UUID
    organization_id: UUID
    requested_by: UUID
    reviewed_by: UUID | None
    status: str
    comment: str | None
    created_at: datetime
    reviewed_at: datetime | None
