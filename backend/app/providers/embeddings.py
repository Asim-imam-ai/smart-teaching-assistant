from functools import lru_cache
from fastapi import HTTPException
from app.core.config import get_settings

@lru_cache

def get_embedding_client():
    from openai import AsyncOpenAI
    s = get_settings()
    if not s.openai_api_key: raise HTTPException(503, detail="OpenAI embeddings not configured")
    return AsyncOpenAI(api_key=s.openai_api_key, timeout=40.0, max_retries=2)

async def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts: return []
    s = get_settings()
    vectors = []
    for start in range(0, len(texts), 64):
        batch = texts[start:start+64]
        result = await get_embedding_client().embeddings.create(model=s.openai_embedding_model, input=batch)
        vectors.extend([item.embedding for item in sorted(result.data, key=lambda x: x.index)])
    return vectors
