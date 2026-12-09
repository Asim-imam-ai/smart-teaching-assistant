"""Isolated HTTP tests with SQLite; production uses PostgreSQL/Neon."""
import os
from pathlib import Path

# Defined before importing app modules (which load settings).
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("COOKIE_SECURE", "false")

import pytest
import httpx
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_db
from app.core.config import get_settings
from app.core.security import read_key
from app.db.base import Base
from app.main import create_app


@pytest.fixture
def signing_keys(tmp_path: Path):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private = tmp_path / "private.pem"
    public = tmp_path / "public.pem"
    private.write_bytes(key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    public.write_bytes(key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    settings = get_settings()
    old_private, old_public = settings.jwt_private_key_path, settings.jwt_public_key_path
    settings.jwt_private_key_path, settings.jwt_public_key_path = private, public
    read_key.cache_clear()
    yield
    settings.jwt_private_key_path, settings.jwt_public_key_path = old_private, old_public
    read_key.cache_clear()


@pytest.fixture
async def session_factory():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest.fixture
async def client(signing_keys, session_factory):
    app = create_app()

    async def override_db():
        async with session_factory() as db:
            try:
                yield db
            except Exception:
                await db.rollback()
                raise

    app.dependency_overrides[get_db] = override_db
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as test_client:
        yield test_client
    app.dependency_overrides.clear()


async def register(client, email: str, password: str = "VeryStrongPass123!") -> dict:
    resp = await client.post("/api/v1/auth/register", json={
        "email": email, "display_name": "Example Student", "password": password,
    })
    assert resp.status_code == 201, resp.text
    return resp.json()


async def login(client, email: str, password: str = "VeryStrongPass123!") -> dict:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()


def bearer(data: dict) -> dict:
    return {"Authorization": f"Bearer {data['access_token']}"}
