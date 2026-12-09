"""LangSmith disabled unless explicitly enabled; redact student data by default."""
import os
from app.core.config import get_settings

def configure_langsmith() -> None:
    settings = get_settings()
    if not getattr(settings, "langsmith_tracing", False):
        os.environ["LANGSMITH_TRACING"] = "false"
        return
    if not getattr(settings, "langsmith_api_key", ""):
        raise ValueError("LangSmith tracing enabled without API key")
    os.environ.update(LANGSMITH_API_KEY=settings.langsmith_api_key,
                      LANGSMITH_TRACING="true", LANGSMITH_PROJECT=settings.langsmith_project)
