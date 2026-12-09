from fastapi import APIRouter, Header, Request, Response

from app.api.dependencies import CurrentUser, DbSession
from app.core.config import get_settings
from app.core.constants import CSRF_HEADER_NAME, REFRESH_COOKIE_NAME
from app.core.exceptions import ApiError
from app.schemas.auth import AuthResponse, LoginRequest
from app.schemas.common import MessageResponse
from app.schemas.users import UserRegister, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])


def set_refresh_cookie(response: Response, token: str) -> None:
    config = get_settings()
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=config.cookie_secure,
        samesite="lax",
        max_age=config.refresh_token_expire_days * 86400,
        path=f"{config.api_v1_prefix}/auth",
    )


def set_csrf_cookie(response: Response, csrf: str) -> None:
    """Readable double-submit token for restoring a browser session after reload.

    The refresh JWT remains HttpOnly; CSRF validation is performed server-side
    against the token hash persisted in the auth session.
    """
    response.set_cookie(
        key="sta_csrf", value=csrf, httponly=False,
        secure=get_settings().cookie_secure, samesite="lax",
        max_age=get_settings().refresh_token_expire_days * 86400, path="/",
    )


def require_cookie_and_csrf(request: Request, csrf: str | None) -> tuple[str, str]:
    refresh = request.cookies.get(REFRESH_COOKIE_NAME)
    if not refresh or not csrf:
        raise ApiError(401, "invalid_session", "Refresh cookie and CSRF header are required")
    origin = request.headers.get("origin")
    if origin and origin.rstrip("/") != get_settings().frontend_url.rstrip("/"):
        raise ApiError(403, "origin_not_allowed", "Request origin not allowed")
    return refresh, csrf


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(payload: UserRegister, db: DbSession):
    return await AuthService(db).register(payload)


@router.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest, response: Response, db: DbSession):
    user, access, refresh, csrf = await AuthService(db).login(str(payload.email), payload.password)
    set_refresh_cookie(response, refresh)
    set_csrf_cookie(response, csrf)
    return AuthResponse(access_token=access, expires_in=get_settings().access_token_expire_minutes * 60,
                        csrf_token=csrf, user=UserResponse.model_validate(user))


@router.post("/refresh", response_model=AuthResponse)
async def refresh(
    request: Request, response: Response, db: DbSession,
    csrf: str | None = Header(None, alias=CSRF_HEADER_NAME),
):
    refresh_token, csrf_token = require_cookie_and_csrf(request, csrf)
    user, access, new_refresh, new_csrf = await AuthService(db).refresh(refresh_token, csrf_token)
    set_refresh_cookie(response, new_refresh)
    set_csrf_cookie(response, new_csrf)
    return AuthResponse(access_token=access, expires_in=get_settings().access_token_expire_minutes * 60,
                        csrf_token=new_csrf, user=UserResponse.model_validate(user))


@router.post("/logout", response_model=MessageResponse)
async def logout(
    request: Request, response: Response, db: DbSession, user: CurrentUser,
    csrf: str | None = Header(None, alias=CSRF_HEADER_NAME),
):
    refresh_token, csrf_token = require_cookie_and_csrf(request, csrf)
    await AuthService(db).logout(refresh_token, csrf_token, user.id)
    response.delete_cookie(REFRESH_COOKIE_NAME, path=f"{get_settings().api_v1_prefix}/auth")
    response.delete_cookie("sta_csrf", path="/")
    return MessageResponse(message="Logged out")
