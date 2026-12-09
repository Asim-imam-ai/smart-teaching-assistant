"""Idempotent worker pipeline; never use a request-bound AsyncSession in a worker."""
import logging
from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.document_chunk import DocumentChunk
from app.db.repositories.document_repository import DocumentRepository
from app.ingestion.loaders.pdf_loader import parse_pdf
from app.ingestion.loaders.docx_loader import parse_docx
from app.ingestion.loaders.text_loader import parse_text
from app.ingestion.splitter import split_pages
from app.ingestion.metadata import namespace_for, vector_id
from app.providers.object_storage import get_object
from app.providers.embeddings import embed_texts
from app.providers.pinecone import upsert_vectors, delete_vectors

logger = logging.getLogger(__name__)

async def process_document(db: AsyncSession, document_id: UUID, job_id: UUID) -> None:
    repo = DocumentRepository(db)
    doc, job = await repo.get(document_id), await repo.job(job_id)
    if not doc or not job or doc.status in {"deleted", "deleting"}: return
    if doc.status == "indexed":
        job.status = "completed"; await db.commit(); return
    if job.status == "completed": return
    job.status, doc.status = "processing", "processing"
    job.attempts += 1
    await db.commit()
    namespace = namespace_for(doc.organization_id, doc.owner_id)
    ids = []
    try:
        data = await get_object(doc.storage_key)
        suffix = doc.filename.rsplit(".", 1)[-1].lower()
        parsed = {"pdf": parse_pdf, "docx": parse_docx, "txt": parse_text}[suffix](data)
        chunks = split_pages(parsed)
        if not chunks: raise ValueError("Document contains no selectable text; OCR is not enabled")
        vectors = await embed_texts([x["text"] for x in chunks])
        if len(vectors) != len(chunks): raise ValueError("Embedding response length mismatch")
        ids = [vector_id(doc.id, doc.processing_version, i) for i in range(len(chunks))]
        await upsert_vectors(namespace, [
            {"id": vid, "values": embedding,
             "metadata": {"document_id": str(doc.id), "version": doc.processing_version}}
            for vid, embedding in zip(ids, vectors)
        ])
        # Recheck after external calls; a deletion can happen during indexing.
        await db.refresh(doc)
        if doc.status in {"deleted", "deleting"}:
            await delete_vectors(namespace, ids)
            return
        old = await repo.chunks(doc.id)
        if old:
            await delete_vectors(namespace, [x.vector_id for x in old if x.vector_id not in ids])
        await db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == doc.id))
        for i, (item, vid) in enumerate(zip(chunks, ids)):
            db.add(DocumentChunk(document_id=doc.id, chunk_index=i, text=item["text"],
                                 vector_id=vid, page_number=item["page_number"],
                                 section=item["section"], processing_version=doc.processing_version))
        doc.status, doc.error_message = "indexed", None
        job.status, job.finished_at, job.error_message = "completed", datetime.now(timezone.utc), None
        await db.commit()
    except Exception as exc:
        await db.rollback()
        # Compensate best-effort for orphaned vectors.
        if ids:
            try: await delete_vectors(namespace, ids)
            except Exception: logger.exception("Vector cleanup failed for document %s", document_id)
        doc, job = await repo.get(document_id), await repo.job(job_id)
        if doc and doc.status not in {"deleted", "deleting"}:
            doc.status = "failed"; doc.error_message = str(exc)[:500]
        if job:
            job.status = "failed"; job.error_message = str(exc)[:500]
        await db.commit()
        logger.exception("Ingestion failed: %s", document_id)
        raise
