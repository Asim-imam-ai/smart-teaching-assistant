"""Cloudflare R2 via the S3 API. Files are never exposed with public bucket URLs."""
import asyncio
from functools import lru_cache
from fastapi import HTTPException
from app.core.config import get_settings

@lru_cache

def _client():
    import boto3
    s = get_settings()
    if not all([s.r2_account_id, s.r2_access_key_id, s.r2_secret_access_key]):
        raise HTTPException(503, detail="Object storage not configured")
    return boto3.client("s3", endpoint_url=f"https://{s.r2_account_id}.r2.cloudflarestorage.com",
                        aws_access_key_id=s.r2_access_key_id, aws_secret_access_key=s.r2_secret_access_key,
                        region_name="auto")

async def put_object(key: str, data: bytes, content_type: str):
    await asyncio.to_thread(_client().put_object, Bucket=get_settings().r2_bucket_name,
                            Key=key, Body=data, ContentType=content_type)

async def get_object(key: str) -> bytes:
    def read():
        response = _client().get_object(Bucket=get_settings().r2_bucket_name, Key=key)
        try: return response["Body"].read()
        finally: response["Body"].close()
    return await asyncio.to_thread(read)

async def delete_object(key: str):
    await asyncio.to_thread(_client().delete_object, Bucket=get_settings().r2_bucket_name, Key=key)
