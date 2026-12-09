"""Assessment lifecycle. Generation is asynchronous and repeatable through a queue."""
import logging
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.exceptions import ApiError
from app.core.config import get_settings
from app.db.models.assessment import Assessment
from app.db.models.question import Question
from app.db.models.answer_key import AnswerKey
from app.db.models.question_source import QuestionSource
from app.db.models.user import User
from app.db.repositories.assessment_repository import AssessmentRepository
from app.db.repositories.topic_repository import TopicRepository
from app.assessment.generator import generate_assessment
from app.assessment.answer_visibility import question_view
from app.retrieval.semantic import retrieve_evidence
from app.retrieval.filters import ensure_accessible_documents, assert_document_access
from app.schemas.assessments import AssessmentGenerateRequest
from app.ingestion.jobs import enqueue_assessment

logger = logging.getLogger(__name__)

class AssessmentService:
    def __init__(self, db: AsyncSession): self.db=db; self.repo=AssessmentRepository(db)

    async def list_owned(self, actor: User) -> list[Assessment]:
        return list((await self.db.scalars(
            select(Assessment).where(Assessment.owner_id == actor.id)
            .order_by(Assessment.created_at.desc()).limit(100)
        )).all())

    async def create(self, actor: User, payload: AssessmentGenerateRequest) -> Assessment:
        topic=await TopicRepository(self.db).get_owned(payload.topic_submission_id,actor.id)
        if not topic: raise ApiError(404,"not_found","Topic submission not found")
        if topic.status == "deleted": raise ApiError(404,"not_found","Topic submission not found")
        if payload.mode == "document_grounded":
            docs=await ensure_accessible_documents(self.db,actor,payload.document_ids)
            if topic.course_id and any(d.course_id not in {None, topic.course_id} for d in docs):
                raise ApiError(422,"course_mismatch","Selected materials belong to a different course")
        assessment=Assessment(owner_id=actor.id, organization_id=topic.organization_id,
                              course_id=topic.course_id, topic_submission_id=topic.id,
                              title=topic.title, subject=topic.subject, grade_level=topic.grade_level,
                              topics=topic.topics, mcq_count=topic.mcq_count,
                              mode=payload.mode, model_id=get_settings().openai_chat_model,
                              source_document_ids=[str(x) for x in payload.document_ids], status="queued")
        self.db.add(assessment); await self.db.commit(); await self.db.refresh(assessment)
        try: await enqueue_assessment(assessment.id)
        except Exception as exc:
            assessment.status="failed"; await self.db.commit()
            raise ApiError(503,"queue_unavailable","Assessment request saved but job queue is unavailable") from exc
        return assessment

    async def retry(self, actor: User, assessment_id: UUID) -> Assessment:
        assessment=await self.get_owned(actor,assessment_id)
        if assessment.status != "failed":
            raise ApiError(409,"not_retryable","Only failed assessments can be retried")
        assessment.status="queued"
        await self.db.commit()
        try: await enqueue_assessment(assessment.id)
        except Exception as exc:
            assessment.status="failed";await self.db.commit()
            raise ApiError(503,"queue_unavailable","Assessment retry could not be queued") from exc
        return assessment

    async def get_owned(self, actor: User, assessment_id: UUID) -> Assessment:
        assessment=await self.repo.get(assessment_id)
        if not assessment or assessment.owner_id != actor.id:
            raise ApiError(404,"not_found","Assessment not found")
        return assessment

    async def get_visible(self, actor: User, assessment_id: UUID) -> Assessment:
        assessment = await self.repo.get(assessment_id)
        if not assessment:
            raise ApiError(404, "not_found", "Assessment not found")
        if assessment.owner_id == actor.id:
            return assessment
        if not assessment.course_id or assessment.status != "completed":
            raise ApiError(404, "not_found", "Assessment not found")
        from sqlalchemy import select
        from app.db.models.approval import Approval
        from app.db.models.course import Course
        from app.db.repositories.course_repository import CourseRepository
        from app.db.repositories.organization_repository import OrganizationRepository
        from app.core.constants import OrganizationRole
        approval = await self.db.scalar(select(Approval).where(
            Approval.assessment_id == assessment.id, Approval.status == "approved"))
        course = await self.db.get(Course, assessment.course_id)
        if not approval or not course or not course.is_active:
            raise ApiError(404, "not_found", "Assessment not found")
        member = await OrganizationRepository(self.db).get_member(course.organization_id, actor.id)
        if not member or member.status != "active":
            raise ApiError(404, "not_found", "Assessment not found")
        if member.role == OrganizationRole.STUDENT:
            enrollment = await CourseRepository(self.db).get_enrollment(course.id, actor.id)
            if enrollment and enrollment.status == "active":
                return assessment
        elif member.role == OrganizationRole.TEACHER and course.teacher_id == actor.id:
            return assessment
        elif member.role == OrganizationRole.ADMIN:
            return assessment
        raise ApiError(404, "not_found", "Assessment not found")

    async def view(self, actor: User, assessment_id: UUID, reveal: bool = False) -> dict:
        assessment=await self.get_visible(actor, assessment_id)
        if reveal and assessment.owner_id != actor.id:
            raise ApiError(403, "answer_key_forbidden", "Answer keys are not available before grading")
        questions=await self.repo.questions(assessment.id) if assessment.status == "completed" else []
        keys=await self.repo.keys([q.id for q in questions]) if reveal else {}
        citations = {}
        for source, chunk, doc in await self.repo.citations([q.id for q in questions]):
            try: await assert_document_access(self.db,actor,doc)
            except ApiError: continue
            citations.setdefault(source.question_id,[]).append({
                "document_id":str(doc.id),"chunk_id":str(chunk.id),"page_number":chunk.page_number})
        views=[]
        for q in questions:
            item=question_view(q,keys.get(q.id),reveal)
            item["sources"]=citations.get(q.id,[])
            views.append(item)
        return {"id":assessment.id, "title":assessment.title, "mode":assessment.mode,
                "status":assessment.status, "created_at":assessment.created_at,
                "questions":views}

    async def process(self, assessment_id: UUID) -> None:
        assessment=await self.repo.get(assessment_id)
        if not assessment or assessment.status == "completed": return
        if assessment.status not in {"queued", "failed"}: return
        assessment.status="processing"; await self.db.commit()
        try:
            topic=await TopicRepository(self.db).get_owned(assessment.topic_submission_id,assessment.owner_id)
            actor=await self.db.get(User,assessment.owner_id)
            if not topic or not actor or actor.status != "active": raise ValueError("Owner/topic unavailable")
            evidence = None
            if assessment.mode == "document_grounded":
                ids=[UUID(value) for value in assessment.source_document_ids]
                evidence=await retrieve_evidence(self.db,actor,ids,"; ".join(topic.topics))
                if not evidence: raise ValueError("No relevant course context found")
            # LangGraph orchestrates planning, verification and bounded repair;
            # Phase 2 generator remains the sole implementation of generation.
            from app.agents.graphs.assessment_graph import build_assessment_graph
            graph = build_assessment_graph()
            output = await graph.ainvoke({
                "topics": topic.topics, "subject": topic.subject, "grade": topic.grade_level,
                "difficulty": topic.difficulty, "language": topic.language,
                "mcq_count": topic.mcq_count,
                "evidence": [{"chunk_id": str(e.chunk_id), "document_id": str(e.document_id),
                              "page_number": e.page_number, "text": e.text} for e in evidence]
                            if evidence is not None else None,
                "retries": 0,
            }, config={"recursion_limit": 16})
            if output.get("status") != "completed":
                raise ValueError("Generated assessment could not be verified")
            from app.assessment.schemas import GeneratedAssessment
            generated = GeneratedAssessment.model_validate(output["result"])
            known_ids={str(x.chunk_id):x.chunk_id for x in evidence or []}
            items=[("mcq",x.question,x.topic,x.options,x.correct_index,None,x.explanation,[],x.source_chunk_ids)
                   for x in generated.mcqs]
            items += [("short",x.question,x.topic,None,None,x.answer,None,x.key_concepts,x.source_chunk_ids)
                      for x in generated.short_questions]
            x=generated.long_question
            items.append(("long",x.question,x.topic,None,None,x.answer,None,x.marking_points,x.source_chunk_ids))
            for position,(kind,prompt,subject,options,index,model_answer,explanation,points,source_ids) in enumerate(items):
                question=Question(assessment_id=assessment.id,position=position,kind=kind,
                                  prompt=prompt,options=options,topic=subject)
                self.db.add(question); await self.db.flush()
                self.db.add(AnswerKey(question_id=question.id,correct_index=index,
                                      model_answer=model_answer,explanation=explanation,marking_points=points))
                for source_id in dict.fromkeys(source_ids):
                    if source_id in known_ids:
                        self.db.add(QuestionSource(question_id=question.id,chunk_id=known_ids[source_id]))
            assessment.status="completed"
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            assessment=await self.repo.get(assessment_id)
            if assessment:
                assessment.status="failed"; await self.db.commit()
            logger.exception("Assessment generation failed: %s",assessment_id)
            raise
