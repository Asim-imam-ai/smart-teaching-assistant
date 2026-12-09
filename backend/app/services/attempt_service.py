"""MCQs receive deterministic grades. Written responses are awaiting human review."""
from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ApiError
from app.db.models.assessment_attempt import AssessmentAttempt
from app.db.models.student_answer import StudentAnswer
from app.db.models.user import User
from app.db.repositories.assessment_repository import AssessmentRepository
from app.services.assessment_service import AssessmentService
from app.assessment.grader import grade_mcq
from app.schemas.attempts import AttemptSubmission

class AttemptService:
    def __init__(self, db: AsyncSession): self.db=db;self.repo=AssessmentRepository(db)

    async def start(self, actor: User, assessment_id: UUID):
        assessment=await AssessmentService(self.db).get_visible(actor, assessment_id)
        if assessment.status != "completed": raise ApiError(409,"not_ready","Assessment not completed")
        attempt=AssessmentAttempt(student_id=actor.id,assessment_id=assessment.id,status="in_progress")
        self.db.add(attempt);await self.db.commit();await self.db.refresh(attempt)
        return attempt

    async def _owned(self, actor: User, attempt_id: UUID):
        attempt=await self.repo.get_attempt(attempt_id)
        if not attempt or attempt.student_id != actor.id: raise ApiError(404,"not_found","Attempt not found")
        return attempt

    async def submit(self, actor: User, attempt_id: UUID, payload: AttemptSubmission):
        attempt=await self._owned(actor,attempt_id)
        if attempt.status != "in_progress": raise ApiError(409,"already_submitted","Attempt already submitted")
        questions=await self.repo.questions(attempt.assessment_id)
        by_id={q.id:q for q in questions}
        if any(x.question_id not in by_id for x in payload.answers):
            raise ApiError(422,"invalid_question","Question does not belong to assessment")
        if set(by_id) != {x.question_id for x in payload.answers}:
            raise ApiError(422,"incomplete","Answer every question before submitting")
        keys=await self.repo.keys(list(by_id))
        correct=0
        for answer in payload.answers:
            question=by_id[answer.question_id]
            if question.kind == "mcq":
                if answer.selected_index is None or answer.text_answer is not None:
                    raise ApiError(422,"invalid_answer","MCQ requires selected_index only")
                passed=grade_mcq(answer.selected_index,keys[question.id].correct_index)
                correct+=int(passed)
            else:
                if not answer.text_answer or answer.selected_index is not None:
                    raise ApiError(422,"invalid_answer","Written answer text is required")
                passed=None
            self.db.add(StudentAnswer(attempt_id=attempt.id,question_id=question.id,
                                      selected_index=answer.selected_index,text_answer=answer.text_answer,is_correct=passed))
        attempt.status="submitted"; attempt.mcq_correct=correct
        attempt.mcq_total=sum(q.kind=="mcq" for q in questions)
        attempt.submitted_at=datetime.now(timezone.utc)
        await self.db.commit()
        # Progress is a derived projection; failure cannot invalidate a submitted attempt.
        try:
            from app.services.progress_service import ProgressService
            await ProgressService(self.db).rebuild(actor.id)
        except Exception:
            import logging
            logging.getLogger(__name__).exception("Progress projection failed")
            await self.db.rollback()
        return await self.result(actor,attempt_id)

    async def result(self, actor: User, attempt_id: UUID) -> dict:
        attempt=await self._owned(actor,attempt_id)
        if attempt.status != "submitted": raise ApiError(409,"not_ready","Attempt is not submitted")
        questions=await self.repo.questions(attempt.assessment_id)
        keys=await self.repo.keys([q.id for q in questions])
        answers={a.question_id:a for a in await self.repo.answers(attempt.id)}
        rows=[]
        for question in questions:
            answer=answers.get(question.id);key=keys[question.id]
            rows.append({"question_id":str(question.id),"kind":question.kind,
                         "selected_index":answer.selected_index if answer else None,
                         "text_answer":answer.text_answer if answer else None,
                         "is_correct":answer.is_correct if answer else None,
                         "correct_index":key.correct_index,"model_answer":key.model_answer,
                         "explanation":key.explanation,"marking_points":key.marking_points,
                         "review_status":"pending_teacher_review" if question.kind != "mcq" else "graded"})
        return {"id":attempt.id,"assessment_id":attempt.assessment_id,"status":attempt.status,
                "mcq_correct":attempt.mcq_correct,"mcq_total":attempt.mcq_total,
                "submitted_at":attempt.submitted_at,"questions":rows}
