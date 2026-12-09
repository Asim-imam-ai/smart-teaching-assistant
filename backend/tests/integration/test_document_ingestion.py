"""Mock external storage, queue, embeddings, Pinecone; exercise actual database pipeline."""
from io import BytesIO
from uuid import UUID
import pytest
from sqlalchemy import select
from app.db.models.document import Document
from app.db.models.document_chunk import DocumentChunk
from app.db.models.ingestion_job import IngestionJob
from app.db.models.user import User
from app.ingestion.pipeline import process_document
import app.ingestion.pipeline as pipeline
import app.services.document_service as document_service

@pytest.mark.asyncio
async def test_document_ingestion(client,session_factory,monkeypatch):
    from tests.conftest import register,login,bearer
    account="ingest@example.com"
    user=await register(client,account)
    credentials=await login(client,account)
    raw=b"Photosynthesis depends on sunlight, carbon dioxide and water. "*30
    memory={}
    async def put(key,data,mime): memory[key]=data
    async def get(key): return memory[key]
    async def enq(*a,**k): return None
    async def embed(texts): return [[0.1]*1536 for text in texts]
    async def upsert(namespace,vectors): memory["vectors"]=vectors
    async def delete(namespace,ids): pass
    monkeypatch.setattr(document_service,"put_object",put)
    monkeypatch.setattr(document_service,"enqueue_document",enq)
    monkeypatch.setattr(pipeline,"get_object",get)
    monkeypatch.setattr(pipeline,"embed_texts",embed)
    monkeypatch.setattr(pipeline,"upsert_vectors",upsert)
    monkeypatch.setattr(pipeline,"delete_vectors",delete)
    response=await client.post("/api/v1/documents",headers=bearer(credentials),
              files={"file":("biology.txt",raw,"text/plain")})
    assert response.status_code==202,response.text
    data=response.json()
    async with session_factory() as db:
        await process_document(db,UUID(data["document"]["id"]),UUID(data["job_id"]))
        chunks=(await db.scalars(select(DocumentChunk))).all()
        assert chunks
        assert len({x.vector_id for x in chunks})==len(chunks)
    status=await client.get("/api/v1/documents/"+data["document"]["id"],headers=bearer(credentials))
    assert status.json()["status"]=="indexed"
