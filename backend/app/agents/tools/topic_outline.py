from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.user import User
from app.db.repositories.topic_repository import TopicRepository

async def get_topic_outline(db: AsyncSession, actor: User, topic_id: UUID) -> list[str]:
    topic = await TopicRepository(db).get_owned(topic_id, actor.id)
    return list(topic.topics) if topic and topic.status != "deleted" else []
