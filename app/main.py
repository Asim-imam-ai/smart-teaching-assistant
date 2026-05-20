from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.auth_routes import router as auth_router
from routes.document_routes import router as document_router
from routes.chat_routes import router as chat_router

from core.config import settings
from db.mongodb import mongo_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events.
    """

    mongo_db.connect_db()

    yield

    mongo_db.close_db()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Smart Teaching Assistant API",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(auth_router)
app.include_router(document_router)
app.include_router(chat_router)

@app.get("/")
def root():
    """
    Root health check endpoint.
    """

    return {
        "message": f"{settings.PROJECT_NAME} is running successfully"
    }