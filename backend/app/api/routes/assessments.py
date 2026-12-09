from uuid import UUID
from fastapi import APIRouter,status
from app.api.dependencies import CurrentUser,DbSession
from app.schemas.assessments import AssessmentGenerateRequest,AssessmentView,AssessmentSummary
from app.services.assessment_service import AssessmentService

router=APIRouter(prefix="/assessments",tags=["assessments"])

@router.get("", response_model=list[AssessmentSummary])
async def list_assessments(db: DbSession, user: CurrentUser):
    return await AssessmentService(db).list_owned(user)

@router.post("/generate",status_code=status.HTTP_202_ACCEPTED)
async def generate(payload:AssessmentGenerateRequest,db:DbSession,user:CurrentUser):
    assessment=await AssessmentService(db).create(user,payload)
    return {"id":assessment.id,"status":assessment.status}

@router.get("/{assessment_id}",response_model=AssessmentView)
async def get_assessment(assessment_id:UUID,db:DbSession,user:CurrentUser):
    return await AssessmentService(db).view(user,assessment_id,reveal=False)

@router.get("/{assessment_id}/study",response_model=AssessmentView)
async def study(assessment_id:UUID,db:DbSession,user:CurrentUser):
    # Explicit study endpoint; client must opt in to answer revealing mode.
    return await AssessmentService(db).view(user,assessment_id,reveal=True)

@router.post("/{assessment_id}/retry",status_code=202)
async def retry_assessment(assessment_id:UUID,db:DbSession,user:CurrentUser):
    assessment=await AssessmentService(db).retry(user,assessment_id)
    return {"id":assessment.id,"status":assessment.status}
