"""Run using: arq workers.main.WorkerSettings"""
import asyncio
import sys

# Psycopg async connections require SelectorEventLoop on Windows.
# Configure this before ARQ creates its event loop.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsSelectorEventLoopPolicy()
    )


from arq.connections import RedisSettings
from app.core.config import get_settings
from app.db.session import close_engine
from workers.ingestion_tasks import ingest_document,generate_assessment_task

async def on_shutdown(ctx: dict):
    await close_engine()

class WorkerSettings:
    functions=[ingest_document,generate_assessment_task]
    redis_settings=RedisSettings.from_dsn(get_settings().redis_url)
    max_jobs=4
    job_timeout=360
    max_tries=1
    on_shutdown=on_shutdown
