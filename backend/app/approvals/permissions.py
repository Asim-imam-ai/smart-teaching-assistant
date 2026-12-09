from app.core.constants import OrganizationRole
from app.core.exceptions import ApiError
from app.db.models.course import Course
from app.db.models.membership import OrganizationMember
from app.db.models.user import User

def require_course_teacher(actor: User, course: Course, membership: OrganizationMember | None) -> None:
    if not course.is_active or not membership or membership.status != "active":
        raise ApiError(404, "not_found", "Course not found")
    if not (membership.role == OrganizationRole.ADMIN or
            (membership.role == OrganizationRole.TEACHER and course.teacher_id == actor.id)):
        raise ApiError(403, "forbidden", "Course teacher or organization admin required")
