from uuid import UUID

from app.db.models.user import User
from tests.conftest import bearer, login, register


async def test_cannot_read_other_students_topics(client):
    await register(client, "one@example.org")
    await register(client, "two@example.org")
    one = await login(client, "one@example.org")
    two = await login(client, "two@example.org")
    created = await client.post("/api/v1/topics", headers=bearer(one), json={
        "title": "Private learning topics", "subject": "Biology", "grade_level": "8",
        "topics": ["Photosynthesis", "Chlorophyll"],
    })
    assert created.status_code == 201, created.text
    topic_id = created.json()["id"]
    forbidden = await client.get(f"/api/v1/topics/{topic_id}", headers=bearer(two))
    assert forbidden.status_code == 404
    items = await client.get("/api/v1/topics", headers=bearer(two))
    assert items.status_code == 200
    assert items.json() == []


async def test_admin_teacher_student_course_permissions(client, session_factory):
    admin_user = await register(client, "admin@example.org")
    teacher_user = await register(client, "teacher@example.org")
    student_user = await register(client, "student@example.org")
    outsider_user = await register(client, "outsider@example.org")

    # In production, only the trusted CLI can perform this promotion.
    async with session_factory() as session:
        admin = await session.get(User, UUID(admin_user["id"]))
        admin.platform_role = "admin"
        await session.commit()

    admin_token = await login(client, "admin@example.org")
    teacher_token = await login(client, "teacher@example.org")
    student_token = await login(client, "student@example.org")
    outsider_token = await login(client, "outsider@example.org")

    forbidden_org = await client.post("/api/v1/organizations", headers=bearer(student_token), json={"name": "Fake School"})
    assert forbidden_org.status_code == 403

    organization = await client.post("/api/v1/organizations", headers=bearer(admin_token), json={"name": "Example School"})
    assert organization.status_code == 201, organization.text
    org_id = organization.json()["id"]

    for user_id, role in [(teacher_user["id"], "teacher"), (student_user["id"], "student")]:
        member = await client.post(
            f"/api/v1/organizations/{org_id}/members",
            headers=bearer(admin_token), json={"user_id": user_id, "role": role},
        )
        assert member.status_code == 201, member.text

    course_data = {"organization_id": org_id, "title": "Grade 8 Biology", "subject": "Biology", "grade_level": "8"}
    teacher_course = await client.post("/api/v1/courses", headers=bearer(teacher_token), json=course_data)
    assert teacher_course.status_code == 201, teacher_course.text
    course_id = teacher_course.json()["id"]

    before_enrollment = await client.post("/api/v1/topics", headers=bearer(student_token), json={
        "title": "Biology revision", "subject": "Biology", "grade_level": "8",
        "topics": ["Photosynthesis"], "course_id": course_id,
    })
    assert before_enrollment.status_code == 403

    enrollment = await client.post(
        f"/api/v1/courses/{course_id}/enrollments",
        headers=bearer(teacher_token), json={"student_id": student_user["id"]},
    )
    assert enrollment.status_code == 201, enrollment.text

    after_enrollment = await client.post("/api/v1/topics", headers=bearer(student_token), json={
        "title": "Biology revision", "subject": "Biology", "grade_level": "8",
        "topics": ["Photosynthesis", "Chlorophyll"], "course_id": course_id,
    })
    assert after_enrollment.status_code == 201, after_enrollment.text
    assert after_enrollment.json()["organization_id"] == org_id
    assert len(after_enrollment.json()["topics"]) == 2

    outsider_attempt = await client.post("/api/v1/topics", headers=bearer(outsider_token), json={
        "title": "Biology revision", "subject": "Biology", "grade_level": "8",
        "topics": ["Photosynthesis"], "course_id": course_id,
    })
    assert outsider_attempt.status_code == 403

    student_courses = await client.get("/api/v1/courses", headers=bearer(student_token))
    assert student_courses.status_code == 200, student_courses.text
    assert [course["id"] for course in student_courses.json()] == [course_id]
    outsider_courses = await client.get("/api/v1/courses", headers=bearer(outsider_token))
    assert outsider_courses.status_code == 200
    assert outsider_courses.json() == []
