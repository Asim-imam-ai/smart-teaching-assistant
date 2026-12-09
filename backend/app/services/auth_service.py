"""Login, rotation, revocation and explicit transaction control."""
from datetime import timedelta
from secrets import compare_digest
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.core.config import get_settings
from app.core.exceptions import ApiError
from app.core.security import (
    hash_password, issue_access_token, opaque_token,
    token_digest, utcnow, verify_password,
)
from app.db.models.auth_session import AuthSession
from app.db.models.user import User
from app.db.repositories.user_repository import UserRepository
from app.schemas.users import UserRegister


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.users = UserRepository(db)

    async def register(self, data: UserRegister) -> User:
        email = str(data.email).lower()
        if await self.users.get_by_email(email):
            raise ApiError(409, "email_exists", "An account with this email already exists")
        user = User(
            email=email,
            display_name=data.display_name,
            password_hash=await run_in_threadpool(hash_password, data.password),
            platform_role="user",
            status="active",
        )
        self.users.add(user)
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise ApiError(409, "email_exists", "An account with this email already exists") from exc
        await self.db.refresh(user)
        return user

    async def login(self, email: str, password: str) -> tuple[User, str, str, str]:
        user = await self.users.get_by_email(email.lower())
        # Use identical public error for absent users and incorrect passwords.
        if user is None or user.status != "active" or not await run_in_threadpool(verify_password, password, user.password_hash):
            raise ApiError(401, "invalid_credentials", "Invalid email or password")
        return await self._create_session(user)

    async def _create_session(self, user: User) -> tuple[User, str, str, str]:
        settings = get_settings()
        refresh = opaque_token()
        csrf = opaque_token()
        session = AuthSession(
            user_id=user.id,
            refresh_token_hash=token_digest(refresh),
            csrf_token_hash=token_digest(csrf),
            expires_at=utcnow() + timedelta(days=settings.refresh_token_expire_days),
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        access = issue_access_token(user.id, session.id)
        return user, access, refresh, csrf

    async def _validate_refresh(self, refresh: str, csrf: str) -> AuthSession:
        session = await self.db.scalar(select(AuthSession).where(
            AuthSession.refresh_token_hash == token_digest(refresh),
            AuthSession.revoked_at.is_(None),
        ))
        if session is None:
            raise ApiError(401, "invalid_session", "Session is invalid or expired")
        expires_at = session.expires_at
        if expires_at.tzinfo is None:  # SQLite test backend stores naive UTC values.
            from datetime import timezone
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= utcnow():
            raise ApiError(401, "invalid_session", "Session is invalid or expired")
        if not compare_digest(session.csrf_token_hash, token_digest(csrf)):
            raise ApiError(403, "csrf_failed", "Invalid CSRF token")
        return session

    async def refresh(self, refresh: str, csrf: str) -> tuple[User, str, str, str]:
        session = await self._validate_refresh(refresh, csrf)
        user = await self.users.get(session.user_id)
        if user is None or user.status != "active":
            raise ApiError(401, "invalid_session", "Session is invalid or expired")
        old_digest = session.refresh_token_hash
        new_refresh = opaque_token()
        new_csrf = opaque_token()
        # Atomic compare-and-swap: only one concurrent refresh can rotate the token.
        result = await self.db.execute(
            update(AuthSession)
            .where(AuthSession.id == session.id, AuthSession.refresh_token_hash == old_digest,
                   AuthSession.revoked_at.is_(None))
            .values(refresh_token_hash=token_digest(new_refresh), csrf_token_hash=token_digest(new_csrf))
        )
        if result.rowcount != 1:
            await self.db.rollback()
            raise ApiError(401, "invalid_session", "Session has already been rotated")
        await self.db.commit()
        access = issue_access_token(user.id, session.id)
        return user, access, new_refresh, new_csrf

    async def logout(self, refresh: str, csrf: str, current_user_id: UUID) -> None:
        session = await self._validate_refresh(refresh, csrf)
        if session.user_id != current_user_id:
            raise ApiError(403, "forbidden", "Session does not belong to the current user")
        await self.db.execute(
            update(AuthSession)
            .where(AuthSession.id == session.id, AuthSession.revoked_at.is_(None))
            .values(revoked_at=utcnow())
        )
        await self.db.commit()
