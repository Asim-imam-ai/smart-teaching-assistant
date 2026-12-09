"""Authenticated request context and injectable services."""
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ApiError
from app.core.security import decode_access_token
from app.db.models.auth_session import AuthSession
from app.db.models.user import User
from app.db.repositories.user_repository import UserRepository
from app.db.session import get_db

DbSession = Annotated[AsyncSession, Depends(get_db)]
_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    db: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    if credentials is None:
        raise ApiError(401, "not_authenticated", "Bearer access token required")
    try:
        user_id, session_id = decode_access_token(credentials.credentials)
    except (jwt.PyJWTError, ValueError, OSError):
        raise ApiError(401, "invalid_token", "Invalid or expired access token") from None
    auth_session = await db.get(AuthSession, session_id)
    if auth_session is None or auth_session.user_id != user_id or auth_session.revoked_at is not None:
        raise ApiError(401, "invalid_token", "Session has been revoked")
    user = await UserRepository(db).get(user_id)
    if user is None or user.status != "active":
        raise ApiError(401, "invalid_token", "User is unavailable")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
