from datetime import datetime
from uuid import UUID
from pydantic import BaseModel
from app.schemas.common import FromORM

class DocumentResponse(FromORM):
    id: UUID
    owner_id: UUID
    organization_id: UUID | None
    course_id: UUID | None
    filename: str
    size_bytes: int
    visibility: str
    status: str
    created_at: datetime

class DocumentUploadResponse(BaseModel):
    document: DocumentResponse
    job_id: UUID

class IngestionJobResponse(FromORM):
    id: UUID
    document_id: UUID
    status: str
    attempts: int
    error_message: str | None
    created_at: datetime

class TopicsExtracted(BaseModel):
    topics: list[str]
    note: str = "Heuristic extraction; review these topics before submitting"
