from fastapi import APIRouter

from app.api.routes import auth, courses, health, organizations, topics, users

from app.api.routes import documents, ingestion, assessments, attempts

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(organizations.router)
api_router.include_router(courses.router)
api_router.include_router(topics.router)

api_router.include_router(documents.router)
api_router.include_router(ingestion.router)
api_router.include_router(assessments.router)
api_router.include_router(attempts.router)

from app.api.routes import chat, conversations, progress, approvals
api_router.include_router(conversations.router)
api_router.include_router(chat.router)
api_router.include_router(progress.router)
api_router.include_router(approvals.router)
