from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.assessment import Assessment
from app.db.models.question import Question
from app.db.models.answer_key import AnswerKey
from app.db.models.assessment_attempt import AssessmentAttempt
from app.db.models.student_answer import StudentAnswer
from app.db.models.question_source import QuestionSource
from app.db.models.document_chunk import DocumentChunk
from app.db.models.document import Document

class AssessmentRepository:
    def __init__(self, db: AsyncSession): self.db = db
    async def get(self, assessment_id: UUID) -> Assessment | None: return await self.db.get(Assessment, assessment_id)
    async def questions(self, assessment_id: UUID) -> list[Question]:
        return list((await self.db.scalars(select(Question).where(Question.assessment_id == assessment_id).order_by(Question.position))).all())
    async def keys(self, question_ids: list[UUID]) -> dict[UUID, AnswerKey]:
        if not question_ids: return {}
        return {x.question_id: x for x in (await self.db.scalars(select(AnswerKey).where(AnswerKey.question_id.in_(question_ids)))).all()}
    async def get_attempt(self, attempt_id: UUID) -> AssessmentAttempt | None: return await self.db.get(AssessmentAttempt, attempt_id)
    async def answers(self, attempt_id: UUID) -> list[StudentAnswer]:
        return list((await self.db.scalars(select(StudentAnswer).where(StudentAnswer.attempt_id == attempt_id))).all())

    async def citations(self, question_ids: list[UUID]):
        if not question_ids: return []
        statement = (select(QuestionSource, DocumentChunk, Document)
            .join(DocumentChunk, QuestionSource.chunk_id == DocumentChunk.id)
            .join(Document, DocumentChunk.document_id == Document.id)
            .where(QuestionSource.question_id.in_(question_ids), Document.status == "indexed"))
        return (await self.db.execute(statement)).all()
