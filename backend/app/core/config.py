"""Typed settings loaded from the project root or backend .env file."""
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_ROOT.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(PROJECT_ROOT / ".env", BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "Smart Teaching Assistant"
    app_env: Literal["development", "test", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    frontend_url: str = "http://localhost:5173"
    database_url: str = Field(min_length=10)

    jwt_private_key_path: Path = BACKEND_ROOT / "secrets/jwt_private.pem"
    jwt_public_key_path: Path = BACKEND_ROOT / "secrets/jwt_public.pem"
    jwt_issuer: str = "smart-teaching-assistant"
    jwt_audience: str = "smart-teaching-api"
    access_token_expire_minutes: int = Field(default=15, ge=1, le=60)
    refresh_token_expire_days: int = Field(default=7, ge=1, le=30)
    cookie_secure: bool = True

    # Phase 2 providers are configured lazily.
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    pinecone_api_key: str = ""
    pinecone_index_name: str = "smart-teaching-assistant-v2"
    pinecone_namespace: str = "smart-teaching-assistant"
    redis_url: str = "redis://localhost:6379/0"
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = "smart-teaching-documents"
    max_document_mb: int = Field(default=8, ge=1, le=50)
    langgraph_checkpoint_enabled: bool = False
    langgraph_checkpoint_url: str = ""
    langgraph_aes_key: str = ""
    langsmith_tracing: bool = False
    langsmith_api_key: str = ""
    langsmith_project: str = "smart-teaching-assistant"


    @model_validator(mode="after")
    def enforce_production_security(self):
        if self.app_env == "production":
            if not self.cookie_secure:
                raise ValueError("COOKIE_SECURE must be true in production")
            if not self.frontend_url.startswith("https://"):
                raise ValueError("FRONTEND_URL must use HTTPS in production")
            if not self.database_url.startswith("postgresql+asyncpg://"):
                raise ValueError("Production requires the PostgreSQL asyncpg driver")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
