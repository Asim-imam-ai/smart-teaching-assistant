from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.learning_profile import LearningProfile
from app.schemas.progress import LearningProfileUpdate
from app.services.progress_service import ProgressService

class LearningService:
    def __init__(self, db: AsyncSession): self.db = db

    async def get_profile(self, student_id: UUID) -> LearningProfile:
        profile = await self.db.scalar(select(LearningProfile).where(LearningProfile.student_id == student_id))
        if profile is None:
            profile = LearningProfile(student_id=student_id, preferred_language="en", objectives=[])
            self.db.add(profile)
            await self.db.commit()
            await self.db.refresh(profile)
        return profile

    async def update_profile(self, student_id: UUID, data: LearningProfileUpdate) -> LearningProfile:
        profile = await self.get_profile(student_id)
        profile.preferred_language = data.preferred_language
        profile.objectives = list(dict.fromkeys(x.strip() for x in data.objectives if x.strip()))[:10]
        await self.db.commit()
        return profile

    async def learning_plan(self, student_id: UUID) -> list[dict]:
        return await ProgressService(self.db).recommendations(student_id)
