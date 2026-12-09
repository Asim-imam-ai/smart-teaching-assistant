from uuid import UUID
from fastapi import APIRouter,status
from app.api.dependencies import CurrentUser,DbSession
from app.schemas.attempts import AttemptSubmission,AttemptCreated,AttemptResult
from app.services.attempt_service import AttemptService

router=APIRouter(tags=["attempts"])

@router.post("/assessments/{assessment_id}/attempts",response_model=AttemptCreated,status_code=status.HTTP_201_CREATED)
async def start_attempt(assessment_id:UUID,db:DbSession,user:CurrentUser):
    return await AttemptService(db).start(user,assessment_id)

@router.post("/attempts/{attempt_id}/submit",response_model=AttemptResult)
async def submit_attempt(attempt_id:UUID,payload:AttemptSubmission,db:DbSession,user:CurrentUser):
    return await AttemptService(db).submit(user,attempt_id,payload)

@router.get("/attempts/{attempt_id}/results",response_model=AttemptResult)
async def get_results(attempt_id:UUID,db:DbSession,user:CurrentUser):
    return await AttemptService(db).result(user,attempt_id)
