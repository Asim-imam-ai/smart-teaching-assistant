"""Upload/authorization lifecycle. Upload is committed before durable queue dispatch."""
import hashlib
import logging
from uuid import UUID, uuid4
from fastapi import HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.constants import OrganizationRole
from app.core.exceptions import ApiError
from app.db.models.document import Document
from app.db.models.ingestion_job import IngestionJob
from app.db.models.user import User
from app.db.repositories.document_repository import DocumentRepository
from app.db.repositories.organization_repository import OrganizationRepository
from app.db.repositories.course_repository import CourseRepository
from app.ingestion.validation import read_validated_file
from app.ingestion.metadata import namespace_for
from app.ingestion.jobs import enqueue_document
from app.providers.object_storage import put_object, delete_object
from app.providers.pinecone import delete_vectors
from app.retrieval.filters import assert_document_access

logger = logging.getLogger(__name__)

class DocumentService:
    def __init__(self, db: AsyncSession): self.db=db; self.repo=DocumentRepository(db)

    async def upload(self, actor: User, upload: UploadFile, course_id: UUID | None = None, visibility: str = "private"):
        if visibility not in {"private", "course"} or (visibility == "course") != (course_id is not None):
            raise ApiError(422, "invalid_visibility", "Course documents require a course ID; private files cannot specify a course")
        org_id = None
        if course_id:
            course=await CourseRepository(self.db).get(course_id)
            if not course or not course.is_active: raise ApiError(404,"not_found","Course not found")
            org_id=course.organization_id
            member=await OrganizationRepository(self.db).get_member(org_id,actor.id)
            if not member or member.status != "active" or not (member.role == OrganizationRole.ADMIN or
                member.role == OrganizationRole.TEACHER and course.teacher_id == actor.id):
                raise ApiError(403,"forbidden","Only authorized staff can publish course material")
        raw, filename, mime = await read_validated_file(upload)
        doc_id=uuid4(); key=f"documents/{actor.id}/{doc_id}/{doc_id}{filename[filename.rfind('.'):].lower()}"
        await put_object(key, raw, mime)
        doc=Document(id=doc_id, owner_id=actor.id, organization_id=org_id,
                     course_id=course_id, filename=filename, content_type=mime,
                     storage_key=key, sha256=hashlib.sha256(raw).hexdigest(), size_bytes=len(raw),
                     visibility=visibility, status="pending")
        job=IngestionJob(document_id=doc_id, status="queued")
        try:
            self.db.add_all([doc,job]); await self.db.commit(); await self.db.refresh(doc); await self.db.refresh(job)
        except Exception:
            await self.db.rollback()
            try: await delete_object(key)
            except Exception: logger.exception("Orphaned upload object: %s", key)
            raise
        try: await enqueue_document(doc.id,job.id)
        except Exception as exc:
            job.status="failed";job.error_message="Queue unavailable";doc.status="failed"
            await self.db.commit()
            raise ApiError(503,"queue_unavailable","Upload saved but ingestion queue is unavailable; retry later") from exc
        return doc,job

    async def get_accessible(self, actor: User, doc_id: UUID):
        doc=await self.repo.get(doc_id)
        if not doc: raise ApiError(404,"not_found","Document not found")
        await assert_document_access(self.db,actor,doc)
        return doc

    async def list_owned(self, actor: User): return await self.repo.list_owned(actor.id)

    async def get_job(self, actor: User, job_id: UUID):
        job=await self.repo.job(job_id)
        if not job: raise ApiError(404,"not_found","Job not found")
        await self.get_accessible(actor,job.document_id)
        return job

    async def retry_ingestion(self, actor: User, document_id: UUID):
        doc=await self.get_accessible(actor,document_id)
        if doc.owner_id != actor.id: raise ApiError(403,"forbidden","Only owner can retry")
        if doc.status != "failed": raise ApiError(409,"not_retryable","Only failed documents can be retried")
        job=IngestionJob(document_id=doc.id,status="queued")
        doc.status="pending";doc.error_message=None
        self.db.add(job);await self.db.commit();await self.db.refresh(job)
        try: await enqueue_document(doc.id,job.id)
        except Exception as exc:
            job.status="failed";doc.status="failed";await self.db.commit()
            raise ApiError(503,"queue_unavailable","Ingestion retry could not be queued") from exc
        return doc,job

    async def delete(self, actor: User, document_id: UUID):
        doc=await self.repo.get(document_id)
        if not doc or doc.status=="deleted": raise ApiError(404,"not_found","Document not found")
        if doc.owner_id != actor.id: raise ApiError(404,"not_found","Document not found")
        # Immediate access revocation even if external cleanup fails.
        doc.status="deleting"; await self.db.commit()
        try:
            chunks=await self.repo.chunks(doc.id)
            await delete_vectors(namespace_for(doc.organization_id,doc.owner_id),[c.vector_id for c in chunks])
            await delete_object(doc.storage_key)
            doc.status="deleted"; await self.db.commit()
        except Exception:
            logger.exception("Document cleanup pending: %s", doc.id)
            # inaccessible documents remain marked deleting until cleanup is retried
            raise ApiError(503,"cleanup_pending","Access revoked; document cleanup pending")
