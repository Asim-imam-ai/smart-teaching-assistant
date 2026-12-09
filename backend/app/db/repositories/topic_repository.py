from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.topic_submission import TopicSubmission


class TopicRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_owned(self, topic_id: UUID, owner_id: UUID) -> TopicSubmission | None:
        return await self.db.scalar(
            select(TopicSubmission).where(TopicSubmission.id == topic_id, TopicSubmission.owner_id == owner_id)
        )

    async def list_owned(self, owner_id: UUID) -> list[TopicSubmission]:
        return list((await self.db.scalars(
            select(TopicSubmission)
            .where(TopicSubmission.owner_id == owner_id)
            .order_by(TopicSubmission.created_at.desc())
        )).all())
