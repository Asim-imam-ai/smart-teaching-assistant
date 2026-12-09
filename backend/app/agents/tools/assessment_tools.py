from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.user import User
from app.services.assessment_service import AssessmentService
from app.schemas.assessments import AssessmentGenerateRequest

async def generate_practice_questions(db: AsyncSession, actor: User, topic_submission_id: UUID):
    # Reuse the normal authorized queue; the model is not given arbitrary DB access.
    return await AssessmentService(db).create(actor, AssessmentGenerateRequest(topic_submission_id=topic_submission_id))
