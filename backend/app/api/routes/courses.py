from uuid import UUID

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.courses import CourseCreate, CourseResponse, EnrollmentCreate, EnrollmentResponse
from app.services.course_service import CourseService

router = APIRouter(prefix="/courses", tags=["courses"])


@router.post("", response_model=CourseResponse, status_code=201)
async def create_course(payload: CourseCreate, db: DbSession, user: CurrentUser):
    return await CourseService(db).create(user, payload)


@router.get("", response_model=list[CourseResponse])
async def list_courses(db: DbSession, user: CurrentUser):
    return await CourseService(db).list_for_user(user)


@router.post("/{course_id}/enrollments", response_model=EnrollmentResponse, status_code=201)
async def enroll_student(course_id: UUID, payload: EnrollmentCreate, db: DbSession, user: CurrentUser):
    return await CourseService(db).enroll(user, course_id, payload)
