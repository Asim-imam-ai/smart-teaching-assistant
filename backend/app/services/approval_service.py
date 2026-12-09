from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.approvals.permissions import require_course_teacher
from app.approvals.workflow import ensure_transition
from app.core.exceptions import ApiError
from app.db.models.approval import Approval
from app.db.models.assessment import Assessment
from app.db.models.audit_event import AuditEvent
from app.db.models.course import Course
from app.db.models.user import User
from app.db.repositories.organization_repository import OrganizationRepository

class ApprovalService:
    def __init__(self, db: AsyncSession): self.db = db

    async def request(self, actor: User, assessment_id: UUID) -> Approval:
        assessment = await self.db.get(Assessment, assessment_id)
        if not assessment or assessment.owner_id != actor.id or assessment.status != "completed" or not assessment.course_id:
            raise ApiError(404, "not_found", "Completed course assessment not found")
        course = await self.db.get(Course, assessment.course_id)
        member = await OrganizationRepository(self.db).get_member(course.organization_id, actor.id) if course else None
        if not course: raise ApiError(404, "not_found", "Course not found")
        require_course_teacher(actor, course, member)
        existing = await self.db.scalar(select(Approval).where(Approval.assessment_id == assessment_id))
        if existing: raise ApiError(409, "conflict", "Approval request already exists")
        approval = Approval(assessment_id=assessment_id, course_id=course.id,
                            organization_id=course.organization_id, requested_by=actor.id)
        self.db.add(approval)
        await self.db.commit(); await self.db.refresh(approval)
        return approval

    async def queue(self, actor: User, course_id: UUID) -> list[Approval]:
        course = await self.db.get(Course, course_id)
        if not course: raise ApiError(404, "not_found", "Course not found")
        member = await OrganizationRepository(self.db).get_member(course.organization_id, actor.id)
        require_course_teacher(actor, course, member)
        return list((await self.db.scalars(select(Approval).where(Approval.course_id == course.id)
                                                 .order_by(Approval.created_at.desc()))).all())

    async def decision(self, actor: User, approval_id: UUID, status: str, comment: str | None) -> Approval:
        approval = await self.db.get(Approval, approval_id)
        if not approval: raise ApiError(404, "not_found", "Review not found")
        course = await self.db.get(Course, approval.course_id)
        if not course: raise ApiError(404, "not_found", "Course not found")
        member = await OrganizationRepository(self.db).get_member(course.organization_id, actor.id)
        require_course_teacher(actor, course, member)
        try: ensure_transition(approval.status, status)
        except ValueError as exc: raise ApiError(409, "invalid_state", str(exc)) from exc
        approval.status = status; approval.comment = comment
        approval.reviewed_by = actor.id; approval.reviewed_at = datetime.now(timezone.utc)
        self.db.add(AuditEvent(actor_id=actor.id, organization_id=approval.organization_id,
            resource_id=approval.assessment_id, event_type=f"assessment.{status}", details={"approval_id":str(approval.id)}))
        await self.db.commit(); await self.db.refresh(approval)
        return approval
