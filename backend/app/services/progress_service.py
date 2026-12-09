"""Derives progress from submitted attempts. Idempotent rebuild avoids double counting."""
from uuid import UUID
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.assessment_attempt import AssessmentAttempt
from app.db.models.student_answer import StudentAnswer
from app.db.models.question import Question
from app.db.models.assessment import Assessment
from app.db.models.progress_record import ProgressRecord
from app.learning.mastery_tracker import normalized_topic, summarize_attempts
from app.learning.recommendation_engine import recommend

class ProgressService:
    def __init__(self, db: AsyncSession): self.db = db

    async def rebuild(self, student_id: UUID) -> list[ProgressRecord]:
        statement = (select(Question.topic, StudentAnswer.is_correct, Assessment.course_id)
            .join(StudentAnswer, StudentAnswer.question_id == Question.id)
            .join(AssessmentAttempt, AssessmentAttempt.id == StudentAnswer.attempt_id)
            .join(Assessment, Assessment.id == Question.assessment_id)
            .where(AssessmentAttempt.student_id == student_id,
                   AssessmentAttempt.status == "submitted", Question.kind == "mcq",
                   StudentAnswer.is_correct.is_not(None)))
        rows = (await self.db.execute(statement)).all()
        by_course: dict[UUID | None, list[tuple[str, bool]]] = {}
        for topic, correct, course_id in rows:
            by_course.setdefault(course_id, []).append((topic, bool(correct)))
        await self.db.execute(delete(ProgressRecord).where(ProgressRecord.student_id == student_id))
        for course_id, values in by_course.items():
            display = {}
            normalized = []
            for title, correct in values:
                key = normalized_topic(title)
                display.setdefault(key, title)
                normalized.append((key, correct))
            for key, (answered, correct, score) in summarize_attempts(normalized).items():
                self.db.add(ProgressRecord(student_id=student_id, course_id=course_id,
                    topic_key=key, topic_title=display[key],
                    answered=answered, correct=correct, mastery_score=score))
        await self.db.commit()
        return await self.list_progress(student_id)

    async def list_progress(self, student_id: UUID) -> list[ProgressRecord]:
        return list((await self.db.scalars(select(ProgressRecord)
            .where(ProgressRecord.student_id == student_id)
            .order_by(ProgressRecord.mastery_score)) ).all())

    async def recommendations(self, student_id: UUID) -> list[dict]:
        rows = await self.list_progress(student_id)
        return recommend([{"topic_title": x.topic_title, "answered": x.answered,
                           "correct": x.correct, "mastery_score": x.mastery_score} for x in rows])
