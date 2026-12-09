from fastapi import APIRouter
from app.api.dependencies import CurrentUser, DbSession
from app.schemas.progress import ProgressView, RecommendationView, LearningProfileUpdate, LearningProfileView
from app.services.progress_service import ProgressService
from app.services.learning_service import LearningService

router = APIRouter(prefix="/students/me", tags=["learning"])

@router.get("/progress", response_model=list[ProgressView])
async def progress(db: DbSession, user: CurrentUser):
    return await ProgressService(db).list_progress(user.id)

@router.post("/progress/rebuild", response_model=list[ProgressView])
async def rebuild_progress(db: DbSession, user: CurrentUser):
    return await ProgressService(db).rebuild(user.id)

@router.get("/recommendations", response_model=list[RecommendationView])
async def recommendations(db: DbSession, user: CurrentUser):
    return await ProgressService(db).recommendations(user.id)

@router.get("/profile", response_model=LearningProfileView)
async def get_profile(db: DbSession, user: CurrentUser):
    return await LearningService(db).get_profile(user.id)

@router.put("/profile", response_model=LearningProfileView)
async def update_profile(payload: LearningProfileUpdate, db: DbSession, user: CurrentUser):
    return await LearningService(db).update_profile(user.id, payload)
