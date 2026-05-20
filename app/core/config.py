# from pathlib import Path

# from dotenv import load_dotenv
# from pydantic_settings import BaseSettings, SettingsConfigDict


# BASE_DIR = Path(__file__).resolve().parent.parent.parent

# load_dotenv(BASE_DIR / ".env")


# class Settings(BaseSettings):
#     """
#     Application configuration settings.
#     """

#     # =========================
#     # API Configuration
#     # =========================

#     PROJECT_NAME: str = "smart teaching assistant"

#     VERSION: str = "1.0.0"

#     API_V1_STR: str = "/api/v1"

#     DEBUG: bool = True

#     # =========================
#     # AI / LLM Configuration
#     # =========================

#     GROQ_API_KEY: str = ""

#     OPENAI_API_KEY: str = ""

#     # =========================
#     # Pinecone Vector Database
#     # =========================

#     PINECONE_API_KEY: str = ""

#     PINECONE_INDEX_NAME: str = ""

#     PINECONE_ENVIRONMENT: str = ""

#     # =========================
#     # MongoDB Configuration
#     # =========================

#     MONGODB_URL: str = ""

#     DATABASE_NAME: str = ""

#     # =========================
#     # Authentication & Security
#     # =========================

#     SECRET_KEY: str = ""

#     ALGORITHM: str = "HS256"

#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080

#     # =========================
#     # CORS Configuration
#     # =========================

#     ALLOWED_ORIGINS: list[str] = [
#         "http://localhost:3000",
#         "http://127.0.0.1:3000"
#     ]

#     # =========================
#     # Pydantic Settings Config
#     # =========================

#     model_config = SettingsConfigDict(
#         env_file=".env",
#         env_file_encoding="utf-8",
#         extra="ignore"
#     )


# settings = Settings()



from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    """
    Application configuration settings.
    """

    # ====================================
    # API Configuration
    # ====================================

    PROJECT_NAME: str = "Smart Teaching Assistant"

    VERSION: str = "1.0.0"

    API_V1_STR: str = "/api/v1"

    DEBUG: bool = True

    # ====================================
    # OpenAI Configuration
    # ====================================

    OPENAI_API_KEY: str = ""

    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"

    OPENAI_CHAT_MODEL: str = "gpt-4.1-mini"

    # ====================================
    # Groq Configuration
    # ====================================

    GROQ_API_KEY: str = ""

    # ====================================
    # Pinecone Configuration
    # ====================================

    PINECONE_API_KEY: str = ""

    PINECONE_INDEX_NAME: str = "smart-teaching-assistant"

    PINECONE_ENVIRONMENT: str = "us-east-1"

    # ====================================
    # MongoDB Configuration
    # ====================================

    MONGODB_URL: str = "mongodb://localhost:27017"

    DATABASE_NAME: str = "smart_teaching_assistant"

    # ====================================
    # Authentication & Security
    # ====================================

    SECRET_KEY: str = ""

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080

    # ====================================
    # File Upload Configuration
    # ====================================

    UPLOAD_DIR: str = "upload_docs"

    MAX_FILE_SIZE_MB: int = 20

    # ====================================
    # CORS Configuration
    # ====================================

    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]

    # ====================================
    # Pydantic Settings
    # ====================================

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
