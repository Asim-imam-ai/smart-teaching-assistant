from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import OrganizationRole
from app.core.exceptions import ApiError
from app.core.permissions import ensure_org_role
from app.db.models.audit_event import AuditEvent
from app.db.models.course import Course
from app.db.models.enrollment import Enrollment
from app.db.models.user import User
from app.db.repositories.course_repository import CourseRepository
from app.db.repositories.organization_repository import OrganizationRepository
from app.schemas.courses import CourseCreate, EnrollmentCreate


class CourseService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.courses = CourseRepository(db)
        self.orgs = OrganizationRepository(db)

    async def create(self, actor: User, data: CourseCreate) -> Course:
        org = await self.orgs.get(data.organization_id)
        if not org or org.status != "active":
            raise ApiError(404, "organization_not_found", "Organization not found")
        membership = await self.orgs.get_member(data.organization_id, actor.id)
        ensure_org_role(membership, OrganizationRole.TEACHER, OrganizationRole.ADMIN)
        teacher_id = data.teacher_id or actor.id
        if membership.role == OrganizationRole.TEACHER and teacher_id != actor.id:
            raise ApiError(403, "forbidden", "Teachers can only create their own courses")
        assigned = await self.orgs.get_member(data.organization_id, teacher_id)
        ensure_org_role(assigned, OrganizationRole.TEACHER)
        course = Course(organization_id=data.organization_id, teacher_id=teacher_id,
                        title=data.title.strip(), subject=data.subject.strip(),
                        grade_level=data.grade_level.strip())
        self.db.add(course)
        await self.db.commit()
        await self.db.refresh(course)
        return course

    async def list_for_user(self, actor: User) -> list[Course]:
        return await self.courses.list_for_user(actor.id)

    async def enroll(self, actor: User, course_id: UUID, data: EnrollmentCreate) -> Enrollment:
        course = await self.courses.get(course_id)
        if not course or not course.is_active:
            raise ApiError(404, "course_not_found", "Course not found")
        actor_member = await self.orgs.get_member(course.organization_id, actor.id)
        ensure_org_role(actor_member, OrganizationRole.ADMIN, OrganizationRole.TEACHER)
        if actor_member.role == OrganizationRole.TEACHER and course.teacher_id != actor.id:
            raise ApiError(403, "forbidden", "Not the assigned course teacher")
        member = await self.orgs.get_member(course.organization_id, data.student_id)
        ensure_org_role(member, OrganizationRole.STUDENT)
        if await self.courses.get_enrollment(course_id, data.student_id):
            raise ApiError(409, "already_enrolled", "Student is already enrolled")
        enrollment = Enrollment(course_id=course_id, student_id=data.student_id)
        self.db.add(enrollment)
        self.db.add(AuditEvent(actor_id=actor.id, organization_id=course.organization_id,
                               event_type="course.enrolled", resource_id=course.id,
                               details={"student_id": str(data.student_id)}))
        await self.db.commit()
        await self.db.refresh(enrollment)
        return enrollment
