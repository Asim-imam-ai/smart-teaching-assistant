from uuid import UUID
from app.db.session import get_session_factory
from app.ingestion.pipeline import process_document
from app.services.assessment_service import AssessmentService

async def ingest_document(ctx: dict, document_id: str, job_id: str):
    async with get_session_factory()() as session:
        await process_document(session,UUID(document_id),UUID(job_id))

async def generate_assessment_task(ctx: dict, assessment_id: str):
    async with get_session_factory()() as session:
        await AssessmentService(session).process(UUID(assessment_id))
