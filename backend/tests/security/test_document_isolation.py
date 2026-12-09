import pytest
from uuid import UUID
from tests.conftest import register,login,bearer
from app.db.models.document import Document
from app.retrieval.filters import ensure_accessible_documents
from app.core.exceptions import ApiError
from app.db.models.user import User
from sqlalchemy import select

@pytest.mark.asyncio
async def test_student_cannot_access_another_private_document(client,session_factory):
    alice=await register(client,"alice-doc@example.com")
    bob=await register(client,"bob-doc@example.com")
    async with session_factory() as db:
        document=Document(owner_id=UUID(alice["id"]), filename="lesson.txt", content_type="text/plain",
                          storage_key="private/test/lesson.txt", sha256="a"*64,
                          size_bytes=100, visibility="private",status="indexed")
        db.add(document);await db.commit();await db.refresh(document)
        bob_user=await db.get(User,UUID(bob["id"]))
        with pytest.raises(ApiError):
            await ensure_accessible_documents(db,bob_user,[document.id])
    headers=bearer(await login(client,"bob-doc@example.com"))
    result=await client.get(f"/api/v1/documents/{document.id}",headers=headers)
    assert result.status_code==404
