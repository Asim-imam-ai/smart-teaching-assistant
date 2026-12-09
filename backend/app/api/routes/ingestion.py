from uuid import UUID
from fastapi import APIRouter
from app.api.dependencies import CurrentUser,DbSession
from app.schemas.documents import IngestionJobResponse
from app.services.document_service import DocumentService

router=APIRouter(prefix="/ingestion-jobs",tags=["ingestion"])

@router.get("/{job_id}",response_model=IngestionJobResponse)
async def get_job(job_id:UUID,db:DbSession,user:CurrentUser):
    return await DocumentService(db).get_job(user,job_id)
