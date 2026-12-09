from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.progress_service import ProgressService

async def get_student_progress(db: AsyncSession, student_id: UUID) -> list[dict]:
    records = await ProgressService(db).list_progress(student_id)
    return [{"topic": x.topic_title, "mastery": x.mastery_score,
             "correct": x.correct, "answered": x.answered} for x in records]
