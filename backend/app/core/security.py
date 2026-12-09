"""Argon2id password hashing, RS256 JWTs and opaque refresh-token helpers."""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from secrets import token_urlsafe
from uuid import UUID

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import get_settings

_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, encoded: str) -> bool:
    try:
        return _hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False


def opaque_token() -> str:
    return token_urlsafe(48)


def token_digest(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()


def _resolve_key(path: Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else Path(__file__).resolve().parents[2] / path


@lru_cache(maxsize=8)
def read_key(path: str) -> str:
    return _resolve_key(Path(path)).read_text(encoding="utf-8")


def issue_access_token(user_id: UUID, session_id: UUID) -> str:
    settings = get_settings()
    now = utcnow()
    claims = {
        "sub": str(user_id),
        "sid": str(session_id),
        "type": "access",
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "nbf": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    private_key = read_key(str(settings.jwt_private_key_path))
    return jwt.encode(claims, private_key, algorithm="RS256")


def decode_access_token(token: str) -> tuple[UUID, UUID]:
    settings = get_settings()
    public_key = read_key(str(settings.jwt_public_key_path))
    payload = jwt.decode(
        token,
        public_key,
        algorithms=["RS256"],
        audience=settings.jwt_audience,
        issuer=settings.jwt_issuer,
        options={"require": ["sub", "sid", "exp", "iat", "nbf", "iss", "aud", "type"]},
        leeway=5,
    )
    if payload["type"] != "access":
        raise jwt.InvalidTokenError("Unexpected token type")
    return UUID(payload["sub"]), UUID(payload["sid"])
