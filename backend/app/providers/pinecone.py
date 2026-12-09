# """Async wrappers around the synchronous Pinecone SDK."""
# import asyncio
# from functools import lru_cache
# from fastapi import HTTPException
# from app.core.config import get_settings

# @lru_cache

# def _index():
#     from pinecone import Pinecone
#     s = get_settings()
#     if not s.pinecone_api_key: raise HTTPException(503, detail="Pinecone not configured")
#     return Pinecone(api_key=s.pinecone_api_key).Index(s.pinecone_index_name)

# async def upsert_vectors(namespace: str, vectors: list[dict]):
#     if vectors:
#         for start in range(0, len(vectors), 100):
#             await asyncio.to_thread(_index().upsert, vectors=vectors[start:start+100], namespace=namespace)

# async def query_vectors(namespace: str, vector: list[float], doc_ids: list[str], limit: int = 20):
#     if not doc_ids: return []
#     result = await asyncio.to_thread(_index().query, vector=vector, namespace=namespace,
#                                      top_k=min(limit, 100), include_metadata=False,
#                                      filter={"document_id": {"$in": doc_ids}})
#     return [{"id": hit.id, "score": hit.score} for hit in result.matches]

# async def delete_vectors(namespace: str, ids: list[str]):
#     if not ids: return
#     for start in range(0, len(ids), 1000):
#         await asyncio.to_thread(_index().delete, ids=ids[start:start+1000], namespace=namespace)






"""Async wrappers around the synchronous Pinecone vector SDK."""

import asyncio
import logging
from functools import lru_cache
from typing import Any

from pinecone import Pinecone

from app.core.config import get_settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _index():
    """Create and cache the Pinecone vector index client."""

    settings = get_settings()

    if not settings.pinecone_api_key:
        raise RuntimeError("PINECONE_API_KEY is not configured")

    if not settings.pinecone_index_name:
        raise RuntimeError("PINECONE_INDEX_NAME is not configured")

    client = Pinecone(api_key=settings.pinecone_api_key)

    logger.info(
        "Connecting to Pinecone index: %s",
        settings.pinecone_index_name,
    )

    return client.Index(settings.pinecone_index_name)


async def upsert_vectors(
    namespace: str,
    vectors: list[dict[str, Any]],
) -> None:
    """Insert or update vectors in Pinecone."""

    if not vectors:
        return

    index = _index()

    for start in range(0, len(vectors), 100):
        batch = vectors[start:start + 100]

        response = await asyncio.to_thread(
            index.upsert,
            vectors=batch,
            namespace=namespace,
        )

        logger.info(
            "Pinecone upsert completed: namespace=%s batch_size=%s",
            namespace,
            len(batch),
        )


async def query_vectors(
    namespace: str,
    vector: list[float],
    doc_ids: list[str],
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Retrieve the most similar vectors for selected documents."""

    if not doc_ids:
        return []

    if not vector:
        return []

    result = await asyncio.to_thread(
        _index().query,
        vector=vector,
        namespace=namespace,
        top_k=min(limit, 100),
        include_metadata=False,
        filter={
            "document_id": {
                "$in": doc_ids,
            }
        },
    )

    return [
        {
            "id": hit.id,
            "score": hit.score,
        }
        for hit in result.matches
    ]


async def delete_vectors(
    namespace: str,
    ids: list[str],
) -> None:
    """Delete vectors by ID from Pinecone."""

    if not ids:
        return

    index = _index()

    for start in range(0, len(ids), 1000):
        batch = ids[start:start + 1000]

        await asyncio.to_thread(
            index.delete,
            ids=batch,
            namespace=namespace,
        )

        logger.info(
            "Pinecone deletion completed: namespace=%s deleted_ids_requested=%s",
            namespace,
            len(batch),
        )
