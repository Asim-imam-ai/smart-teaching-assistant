from uuid import UUID, uuid4
from app.core.config import get_settings

async def enqueue_document(document_id: UUID, job_id: UUID) -> None:
    from arq import create_pool
    from arq.connections import RedisSettings
    pool = await create_pool(RedisSettings.from_dsn(get_settings().redis_url))
    try:
        task = await pool.enqueue_job("ingest_document", str(document_id), str(job_id),
                                      _job_id=f"ingest:{job_id}")
        if task is None: raise RuntimeError("Could not enqueue ingestion task")
    finally:
        await pool.aclose()

async def enqueue_assessment(assessment_id: UUID) -> None:
    from arq import create_pool
    from arq.connections import RedisSettings
    pool = await create_pool(RedisSettings.from_dsn(get_settings().redis_url))
    try:
        task = await pool.enqueue_job("generate_assessment_task", str(assessment_id),
                                      _job_id=f"assessment:{assessment_id}:{uuid4()}")
        if task is None: raise RuntimeError("Could not enqueue assessment")
    finally:
        await pool.aclose()
