from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.user import User
from app.retrieval.semantic import retrieve_evidence
from app.retrieval.citations import Evidence

async def search_course_material(db: AsyncSession, actor: User,
                                 document_ids: list[UUID], question: str) -> list[Evidence]:
    # Existing retrieval performs permission checks before the vector search.
    return await retrieve_evidence(db, actor, document_ids, question)
