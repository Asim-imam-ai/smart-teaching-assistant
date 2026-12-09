from tests.conftest import register, login, bearer
import pytest

@pytest.mark.asyncio
async def test_conversations_and_progress_endpoints(client):
    await register(client, "studentp3@example.com")
    tokens = await login(client, "studentp3@example.com")
    headers = bearer(tokens)
    created = await client.post("/api/v1/chat/conversations", json={"title":"Biology review"}, headers=headers)
    assert created.status_code == 201, created.text
    conversation_id = created.json()["id"]
    own = await client.get(f"/api/v1/chat/conversations/{conversation_id}", headers=headers)
    assert own.status_code == 200
    progress = await client.get("/api/v1/students/me/progress", headers=headers)
    assert progress.status_code == 200 and progress.json() == []
    profile = await client.get("/api/v1/students/me/profile", headers=headers)
    assert profile.status_code == 200
