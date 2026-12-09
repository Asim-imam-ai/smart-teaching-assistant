"""FastAPI application factory and request lifecycle."""
from contextlib import asynccontextmanager, AsyncExitStack
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, new_request_id, request_id_context
from app.db.session import close_engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Smart Teaching Assistant starting")
    from app.observability.langsmith_client import configure_langsmith
    configure_langsmith()
    async with AsyncExitStack() as stack:
        _app.state.agent_checkpointer = None
        if get_settings().langgraph_checkpoint_enabled:
            from app.memory.checkpointer import create_checkpointer
            _app.state.agent_checkpointer = await stack.enter_async_context(create_checkpointer())
        try:
            yield
        finally:
            await close_engine()


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-CSRF-Token", "X-Request-ID"],
    )

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        identifier = new_request_id()
        ctx_token = request_id_context.set(identifier)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = identifier
            return response
        finally:
            request_id_context.reset(ctx_token)

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
