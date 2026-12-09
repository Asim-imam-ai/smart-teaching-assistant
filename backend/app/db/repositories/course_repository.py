from uuid import UUID

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.course import Course
from app.db.models.enrollment import Enrollment
from app.db.models.membership import OrganizationMember


class CourseRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, course_id: UUID) -> Course | None:
        return await self.db.get(Course, course_id)

    async def get_enrollment(self, course_id: UUID, student_id: UUID) -> Enrollment | None:
        return await self.db.scalar(
            select(Enrollment).where(Enrollment.course_id == course_id, Enrollment.student_id == student_id)
        )

    async def list_for_user(self, user_id: UUID) -> list[Course]:
        # Membership is checked for all roles, including students with enrollments.
        statement = (
            select(Course)
            .join(OrganizationMember, OrganizationMember.organization_id == Course.organization_id)
            .outerjoin(
                Enrollment,
                and_(Enrollment.course_id == Course.id,
                     Enrollment.student_id == user_id,
                     Enrollment.status == "active"),
            )
            .where(
                OrganizationMember.user_id == user_id,
                OrganizationMember.status == "active",
                Course.is_active.is_(True),
                or_(
                    OrganizationMember.role == "admin",
                    and_(OrganizationMember.role == "teacher", Course.teacher_id == user_id),
                    and_(OrganizationMember.role == "student", Enrollment.id.is_not(None)),
                ),
            )
            .order_by(Course.created_at.desc())
        )
        return list((await self.db.scalars(statement)).all())
