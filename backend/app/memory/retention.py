from datetime import datetime, timezone, timedelta
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.conversation import Conversation
from app.db.models.message import Message

async def remove_old_conversations(db: AsyncSession, days: int = 180) -> int:
    if days < 1: raise ValueError("Retention days must be positive")
    limit = datetime.now(timezone.utc) - timedelta(days=days)
    # Explicit deletion because SQLite tests do not enforce cascade by default.
    ids = (await db.scalars(select(Conversation.id).where(Conversation.updated_at < limit))).all()
    if ids:
        await db.execute(delete(Message).where(Message.conversation_id.in_(ids)))
        await db.execute(delete(Conversation).where(Conversation.id.in_(ids)))
        await db.commit()
    return len(ids)
