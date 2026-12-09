from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.user import User
from app.db.repositories.document_repository import DocumentRepository
from app.ingestion.metadata import namespace_for
from app.providers.embeddings import embed_texts
from app.providers.pinecone import query_vectors
from app.retrieval.filters import ensure_accessible_documents
from app.retrieval.citations import Evidence

async def retrieve_evidence(db: AsyncSession, actor: User, document_ids: list[UUID], query: str) -> list[Evidence]:
    documents = await ensure_accessible_documents(db, actor, document_ids)
    if not documents: return []
    namespace = namespace_for(documents[0].organization_id, documents[0].owner_id)
    vector = (await embed_texts([query]))[0]
    hits = await query_vectors(namespace, vector, [str(x.id) for x in documents], limit=20)
    indexed = await DocumentRepository(db).chunks_by_vectors([x.id for x in documents], [x["id"] for x in hits])
    by_vector = {c.vector_id: c for c in indexed}
    return [Evidence(chunk_id=by_vector[h["id"]].id, document_id=by_vector[h["id"]].document_id,
                     page_number=by_vector[h["id"]].page_number, text=by_vector[h["id"]].text)
            for h in hits if h["id"] in by_vector and h["score"] >= 0.2]
