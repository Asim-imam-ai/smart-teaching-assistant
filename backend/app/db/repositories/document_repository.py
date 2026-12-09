from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.document import Document
from app.db.models.document_chunk import DocumentChunk
from app.db.models.ingestion_job import IngestionJob

class DocumentRepository:
    def __init__(self, db: AsyncSession): self.db = db
    async def get(self, doc_id: UUID) -> Document | None: return await self.db.get(Document, doc_id)
    async def job(self, job_id: UUID) -> IngestionJob | None: return await self.db.get(IngestionJob, job_id)
    async def list_owned(self, user_id: UUID) -> list[Document]:
        return list((await self.db.scalars(select(Document).where(Document.owner_id == user_id, Document.status != "deleted").order_by(Document.created_at.desc()))).all())
    async def chunks(self, doc_id: UUID) -> list[DocumentChunk]:
        return list((await self.db.scalars(select(DocumentChunk).where(DocumentChunk.document_id == doc_id).order_by(DocumentChunk.chunk_index))).all())
    async def chunks_by_vectors(self, doc_ids: list[UUID], vector_ids: list[str]) -> list[DocumentChunk]:
        if not doc_ids or not vector_ids: return []
        return list((await self.db.scalars(select(DocumentChunk).join(Document, DocumentChunk.document_id == Document.id).where(Document.id.in_(doc_ids), Document.status == "indexed", DocumentChunk.vector_id.in_(vector_ids)))).all())
