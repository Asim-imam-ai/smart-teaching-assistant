from __future__ import annotations
"""Owner-scoped conversation persistence and trusted tutoring context."""
import asyncio
import logging
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ApiError
from app.db.models.conversation import Conversation
from app.db.models.message import Message
from app.db.models.course import Course
from app.db.models.user import User
from app.db.repositories.course_repository import CourseRepository
from app.db.repositories.organization_repository import OrganizationRepository
from app.core.constants import OrganizationRole
from app.agents.tools.knowledge_search import search_course_material
from app.memory.conversation_memory import history_window
from app.schemas.chat import ChatRequest
from app.schemas.conversations import ConversationCreate

logger = logging.getLogger(__name__)

_CHECKPOINT_RETRY_ATTEMPTS = 3
_CHECKPOINT_RETRY_DELAYS = (0.25, 0.5)


def _transient_pg_errors() -> tuple[type[BaseException], ...]:
    errors: list[type[BaseException]] = []
    try:
        import psycopg
        errors.extend([psycopg.OperationalError, psycopg.InterfaceError])
    except ImportError:
        pass
    try:
        import psycopg_pool
        errors.append(psycopg_pool.PoolTimeout)
    except ImportError:
        pass
    return tuple(errors)


async def _refresh_checkpointer_pool(checkpointer: object | None) -> None:
    pool = getattr(checkpointer, "conn", None)
    check_fn = getattr(pool, "check", None)
    if callable(check_fn):
        try:
            await check_fn()
        except Exception:
            logger.warning("Checkpointer pool health check failed during recovery", exc_info=True)


async def _invoke_tutor_graph_with_retry(graph, payload: dict, config: dict, checkpointer=None) -> dict:
    transient_errors = _transient_pg_errors()
    for attempt in range(1, _CHECKPOINT_RETRY_ATTEMPTS + 1):
        try:
            return await graph.ainvoke(payload, config=config)
        except Exception as exc:
            if not transient_errors or not isinstance(exc, transient_errors) or attempt >= _CHECKPOINT_RETRY_ATTEMPTS:
                raise
            delay = _CHECKPOINT_RETRY_DELAYS[min(attempt - 1, len(_CHECKPOINT_RETRY_DELAYS) - 1)]
            logger.warning(
                "Transient PostgreSQL checkpointer error on attempt %s/%s: %s; refreshing pool and retrying in %.2fs",
                attempt,
                _CHECKPOINT_RETRY_ATTEMPTS,
                exc,
                delay,
            )
            await _refresh_checkpointer_pool(checkpointer)
            await asyncio.sleep(delay)
    raise RuntimeError("Unreachable")

class ConversationService:
    def __init__(self, db: AsyncSession): self.db = db

    async def owned(self, user: User, conversation_id: UUID) -> Conversation:
        conversation = await self.db.get(Conversation, conversation_id)
        if not conversation or conversation.owner_id != user.id or conversation.status != "active":
            raise ApiError(404, "not_found", "Conversation not found")
        return conversation

    async def _course_access(self, user: User, course_id: UUID) -> Course:
        course = await CourseRepository(self.db).get(course_id)
        if not course or not course.is_active:
            raise ApiError(404, "not_found", "Course not found")
        member = await OrganizationRepository(self.db).get_member(course.organization_id, user.id)
        if not member or member.status != "active":
            raise ApiError(404, "not_found", "Course not found")
        if member.role == OrganizationRole.STUDENT:
            enrollment = await CourseRepository(self.db).get_enrollment(course_id, user.id)
            if not enrollment or enrollment.status != "active":
                raise ApiError(404, "not_found", "Course not found")
        elif member.role == OrganizationRole.TEACHER and course.teacher_id != user.id:
            raise ApiError(404, "not_found", "Course not found")
        return course

    async def create(self, user: User, data: ConversationCreate) -> Conversation:
        course = await self._course_access(user, data.course_id) if data.course_id else None
        conversation = Conversation(owner_id=user.id, organization_id=course.organization_id if course else None,
                                    course_id=data.course_id, title=data.title.strip())
        self.db.add(conversation)
        await self.db.commit(); await self.db.refresh(conversation)
        return conversation

    async def list(self, user: User) -> list[Conversation]:
        return list((await self.db.scalars(select(Conversation).where(
            Conversation.owner_id == user.id, Conversation.status == "active")
            .order_by(Conversation.updated_at.desc()).limit(100))).all())

    async def messages(self, user: User, conversation_id: UUID) -> list[Message]:
        await self.owned(user, conversation_id)
        return list((await self.db.scalars(select(Message).where(
            Message.conversation_id == conversation_id).order_by(Message.created_at, Message.id).limit(200))).all())

    async def respond(self, user: User, conversation_id: UUID, data: ChatRequest, checkpointer=None) -> dict:
        conversation = await self.owned(user, conversation_id)
        if conversation.course_id: await self._course_access(user, conversation.course_id)
        from app.retrieval.filters import ensure_accessible_documents
        documents = await ensure_accessible_documents(self.db, user, data.document_ids)
        if conversation.course_id and any(d.course_id not in {None, conversation.course_id} for d in documents):
            raise ApiError(422, "invalid_documents", "Document outside conversation course")
        if conversation.course_id is None and any(d.course_id is not None for d in documents):
            raise ApiError(422, "invalid_documents", "Course documents need a course conversation")
        history = await self.messages(user, conversation_id)
        # Model is called only after the authorization checks, and receives bounded history.
        evidence = await search_course_material(self.db, user, data.document_ids, data.message) if documents else []
        from app.agents.graphs.tutor_graph import build_tutor_graph
        graph = build_tutor_graph(checkpointer=checkpointer)
        state = await _invoke_tutor_graph_with_retry(
            graph,
            {"question": data.message,
             "document_ids": [str(x.id) for x in documents],
             "course_id": str(conversation.course_id) if conversation.course_id else None,
             "history": history_window([{"role": m.role, "content": m.content} for m in history]),
             "evidence": [{"chunk_id": str(e.chunk_id), "document_id": str(e.document_id),
                           "page_number": e.page_number, "text": e.text} for e in evidence]},
            config={"configurable": {"thread_id": str(conversation.id)}, "recursion_limit": 8},
            checkpointer=checkpointer,
        )
        # Chat graph has no external side effects: write user+assistant messages atomically.
        outgoing = Message(conversation_id=conversation.id, role="assistant", content=state["answer"],
                           sources=state.get("citations", []))
        self.db.add_all([Message(conversation_id=conversation.id, role="user", content=data.message,
                                 sources=[]), outgoing])
        try:
            await self.db.commit(); await self.db.refresh(outgoing)
        except Exception:
            await self.db.rollback(); raise
        return {"conversation_id": conversation.id, "message_id": outgoing.id,
                "answer": outgoing.content, "sources": outgoing.sources,
                "source_mode": state.get("source_mode", "general_knowledge")}
