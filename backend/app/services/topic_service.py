from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import OrganizationRole
from app.core.exceptions import ApiError
from app.db.models.topic_submission import TopicSubmission
from app.db.models.user import User
from app.db.repositories.course_repository import CourseRepository
from app.db.repositories.organization_repository import OrganizationRepository
from app.db.repositories.topic_repository import TopicRepository
from app.schemas.topics import TopicCreate


class TopicService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.topics = TopicRepository(db)
        self.courses = CourseRepository(db)
        self.organizations = OrganizationRepository(db)

    async def submit(self, actor: User, data: TopicCreate) -> TopicSubmission:
        organization_id = data.organization_id
        if data.course_id:
            course = await self.courses.get(data.course_id)
            if not course or not course.is_active:
                raise ApiError(404, "course_not_found", "Course not found")
            if organization_id and organization_id != course.organization_id:
                raise ApiError(422, "organization_mismatch", "Course and organization do not match")
            organization_id = course.organization_id
            member = await self.organizations.get_member(organization_id, actor.id)
            if not member or member.status != "active":
                raise ApiError(403, "forbidden", "Not a member of this organization")
            if member.role == OrganizationRole.STUDENT:
                enrollment = await self.courses.get_enrollment(course.id, actor.id)
                if not enrollment or enrollment.status != "active":
                    raise ApiError(403, "forbidden", "Student is not enrolled in this course")
            elif member.role == OrganizationRole.TEACHER and course.teacher_id != actor.id:
                raise ApiError(403, "forbidden", "Teacher is not assigned to this course")
        elif organization_id:
            organization = await self.organizations.get(organization_id)
            member = await self.organizations.get_member(organization_id, actor.id)
            if not organization or organization.status != "active" or not member or member.status != "active":
                raise ApiError(403, "forbidden", "Not a member of this organization")

        submission = TopicSubmission(
            owner_id=actor.id, organization_id=organization_id,
            course_id=data.course_id, title=data.title.strip(), subject=data.subject.strip(),
            grade_level=data.grade_level.strip(), topics=data.topics,
            difficulty=str(data.difficulty), language=data.language,
            mcq_count=data.mcq_count, status="submitted",
        )
        self.db.add(submission)
        await self.db.commit()
        await self.db.refresh(submission)
        return submission

    async def list_owned(self, actor: User) -> list[TopicSubmission]:
        return await self.topics.list_owned(actor.id)

    async def get_owned(self, actor: User, topic_id: UUID) -> TopicSubmission:
        topic = await self.topics.get_owned(topic_id, actor.id)
        if not topic:
            raise ApiError(404, "topic_not_found", "Topic submission not found")
        return topic
