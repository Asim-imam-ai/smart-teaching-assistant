import asyncio
import base64
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import psycopg
import pytest
from psycopg_pool import AsyncConnectionPool

from app.core.config import get_settings
from app.db.models.conversation import Conversation
from app.db.models.user import User
from app.memory.checkpointer import create_checkpointer
from app.schemas.chat import ChatRequest
from app.services.conversation_service import ConversationService


@pytest.mark.asyncio
async def test_create_checkpointer_configures_pool_health_checks_and_timeouts(monkeypatch):
    captured: dict = {}
    pool_events: list[str] = []

    class FakePool:
        check_connection = AsyncConnectionPool.check_connection

        def __class_getitem__(cls, _item):
            return cls

        def __init__(self, **kwargs):
            captured["pool_kwargs"] = kwargs

        async def open(self, wait=False):
            pool_events.append(f"open:{wait}")

        async def close(self):
            pool_events.append("close")

    class FakeSaver:
        def __init__(self, conn, serde=None):
            captured["saver_conn"] = conn
            captured["saver_serde"] = serde

        async def setup(self):
            pool_events.append("setup")

    settings = get_settings()
    old_url = settings.database_url
    old_key = settings.langgraph_aes_key
    settings.database_url = "postgresql+asyncpg://user:pass@localhost:5432/db?ssl=true"
    settings.langgraph_aes_key = base64.b64encode(b"0" * 32).decode("ascii")

    monkeypatch.setattr("psycopg_pool.AsyncConnectionPool", FakePool)
    monkeypatch.setattr("langgraph.checkpoint.postgres.aio.AsyncPostgresSaver", FakeSaver)

    try:
        async with create_checkpointer() as saver:
            assert isinstance(saver, FakeSaver)
    finally:
        settings.database_url = old_url
        settings.langgraph_aes_key = old_key

    pool_kwargs = captured["pool_kwargs"]
    assert pool_kwargs["check"] is AsyncConnectionPool.check_connection
    assert pool_kwargs["max_lifetime"] == 300.0
    assert pool_kwargs["max_idle"] == 120.0
    assert pool_kwargs["timeout"] == 15.0
    assert pool_kwargs["reconnect_timeout"] == 30.0
    assert pool_kwargs["kwargs"]["connect_timeout"] == 10
    assert pool_kwargs["kwargs"]["keepalives"] == 1
    assert pool_kwargs["kwargs"]["autocommit"] is True
    assert pool_kwargs["kwargs"]["prepare_threshold"] == 0
    assert "sslmode=require" in pool_kwargs["conninfo"]
    assert pool_events == ["open:True", "setup", "close"]


@pytest.mark.asyncio
async def test_conversation_respond_retries_transient_pg_error_and_refreshes_pool(
    session_factory, monkeypatch
):
    async with session_factory() as db:
        user = User(
            id=uuid4(),
            email="chat-retry@example.com",
            password_hash="hashed",
            display_name="Chat User",
            status="active",
        )
        conv = Conversation(id=uuid4(), owner_id=user.id, title="RAG Chat", status="active")
        db.add_all([user, conv])
        await db.commit()

        pool_check = AsyncMock()
        fake_checkpointer = SimpleNamespace(conn=SimpleNamespace(check=pool_check))

        attempts = 0

        class FakeGraph:
            async def ainvoke(self, payload, config):
                nonlocal attempts
                attempts += 1
                if attempts == 1:
                    raise psycopg.OperationalError(
                        "consuming input failed: could not receive data from server: "
                        "Software caused connection abort (10053)"
                    )
                return {
                    "answer": f"Recovered answer for: {payload['question']}",
                    "citations": [],
                    "source_mode": "general_knowledge",
                }

        monkeypatch.setattr(
            "app.agents.graphs.tutor_graph.build_tutor_graph",
            lambda checkpointer=None: FakeGraph(),
        )

        service = ConversationService(db)
        res = await service.respond(
            user,
            conv.id,
            ChatRequest(message="Explain RAG", document_ids=[]),
            checkpointer=fake_checkpointer,
        )
        assert attempts == 2
        assert pool_check.await_count == 1
        assert res["answer"] == "Recovered answer for: Explain RAG"

        msgs = await service.messages(user, conv.id)
        assert len(msgs) == 2
        assert {m.role for m in msgs} == {"user", "assistant"}


@pytest.mark.asyncio
async def test_conversation_respond_does_not_hide_persistent_pg_error(
    session_factory, monkeypatch
):
    async with session_factory() as db:
        user = User(
            id=uuid4(),
            email="chat-fail@example.com",
            password_hash="hashed",
            display_name="Chat User",
            status="active",
        )
        conv = Conversation(id=uuid4(), owner_id=user.id, title="RAG Chat", status="active")
        db.add_all([user, conv])
        await db.commit()

        pool_check = AsyncMock()
        fake_checkpointer = SimpleNamespace(conn=SimpleNamespace(check=pool_check))

        class FailingGraph:
            async def ainvoke(self, payload, config):
                raise psycopg.OperationalError("connection refused")

        monkeypatch.setattr(
            "app.agents.graphs.tutor_graph.build_tutor_graph",
            lambda checkpointer=None: FailingGraph(),
        )

        service = ConversationService(db)
        with pytest.raises(psycopg.OperationalError, match="connection refused"):
            await service.respond(
                user,
                conv.id,
                ChatRequest(message="Explain RAG", document_ids=[]),
                checkpointer=fake_checkpointer,
            )
        assert pool_check.await_count == 2


@pytest.mark.asyncio
async def test_consecutive_and_simultaneous_rag_conversations(tmp_path, monkeypatch):
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from app.db.base import Base

    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'concurrent.db'}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    local_factory = async_sessionmaker(engine, expire_on_commit=False)

    try:
        async with local_factory() as setup_db:
            user = User(
                id=uuid4(),
                email="chat-concurrent@example.com",
                password_hash="hashed",
                display_name="Concurrent User",
                status="active",
            )
            conv1 = Conversation(id=uuid4(), owner_id=user.id, title="Conv 1", status="active")
            conv2 = Conversation(id=uuid4(), owner_id=user.id, title="Conv 2", status="active")
            setup_db.add_all([user, conv1, conv2])
            await setup_db.commit()

        class EchoGraph:
            async def ainvoke(self, payload, config):
                await asyncio.sleep(0.01)
                return {
                    "answer": f"[{config['configurable']['thread_id']}] {payload['question']} (history={len(payload['history'])})",
                    "citations": [],
                    "source_mode": "general_knowledge",
                }

        monkeypatch.setattr(
            "app.agents.graphs.tutor_graph.build_tutor_graph",
            lambda checkpointer=None: EchoGraph(),
        )

        async def send_turn(conv_id, text):
            async with local_factory() as db:
                return await ConversationService(db).respond(
                    user,
                    conv_id,
                    ChatRequest(message=text, document_ids=[]),
                    checkpointer=None,
                )

        # Consecutive turns in conv1
        r1 = await send_turn(conv1.id, "First question")
        r2 = await send_turn(conv1.id, "Follow-up question")
        assert "history=0" in r1["answer"]
        assert "history=2" in r2["answer"]

        # Simultaneous turns across conv1 and conv2
        s1, s2 = await asyncio.gather(
            send_turn(conv1.id, "Concurrent conv1"),
            send_turn(conv2.id, "Concurrent conv2"),
        )
        assert str(conv1.id) in s1["answer"]
        assert str(conv2.id) in s2["answer"]
        assert "history=4" in s1["answer"]
        assert "history=0" in s2["answer"]
    finally:
        await engine.dispose()
