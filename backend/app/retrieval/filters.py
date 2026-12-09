"""A separate DB authorization check is mandatory before any vector search."""
from uuid import UUID
from app.core.constants import OrganizationRole
from app.core.exceptions import ApiError
from app.db.models.document import Document
from app.db.models.user import User
from app.db.repositories.course_repository import CourseRepository
from app.db.repositories.organization_repository import OrganizationRepository
from sqlalchemy.ext.asyncio import AsyncSession

async def assert_document_access(db: AsyncSession, actor: User, doc: Document, write: bool = False) -> None:
    if doc.status in {"deleted", "deleting"}: raise ApiError(404, "not_found", "Document not found")
    if doc.owner_id == actor.id: return
    if write or doc.visibility != "course" or not doc.course_id or not doc.organization_id:
        raise ApiError(404, "not_found", "Document not found")
    org = OrganizationRepository(db)
    member = await org.get_member(doc.organization_id, actor.id)
    if not member or member.status != "active": raise ApiError(404, "not_found", "Document not found")
    if member.role == OrganizationRole.ADMIN: return
    course = await CourseRepository(db).get(doc.course_id)
    if not course or not course.is_active or course.organization_id != doc.organization_id:
        raise ApiError(404, "not_found", "Document not found")
    if member.role == OrganizationRole.TEACHER and course.teacher_id == actor.id: return
    if member.role == OrganizationRole.STUDENT:
        enrolled = await CourseRepository(db).get_enrollment(doc.course_id, actor.id)
        if enrolled and enrolled.status == "active": return
    raise ApiError(404, "not_found", "Document not found")

async def ensure_accessible_documents(db: AsyncSession, actor: User, doc_ids: list[UUID]) -> list[Document]:
    if len(doc_ids) > 10 or len(set(doc_ids)) != len(doc_ids):
        raise ApiError(422, "invalid_documents", "Choose up to 10 unique documents")
    documents=[]
    for doc_id in doc_ids:
        doc = await db.get(Document, doc_id)
        if doc is None: raise ApiError(404, "not_found", "Document not found")
        await assert_document_access(db, actor, doc)
        if doc.status != "indexed": raise ApiError(409, "not_ready", "Document indexing is incomplete")
        documents.append(doc)
    if len({str(doc.organization_id) if doc.organization_id else f"private-{doc.owner_id}" for doc in documents}) != 1 and documents:
        raise ApiError(422, "mixed_namespace", "Select documents from a single authorized collection")
    return documents
