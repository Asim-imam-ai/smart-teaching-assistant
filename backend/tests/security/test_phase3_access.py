from tests.conftest import register, login, bearer
import pytest

@pytest.mark.asyncio
async def test_cross_user_conversation_denied(client):
    await register(client, "ownerp3@example.com")
    await register(client, "outsiderp3@example.com")
    owner = bearer(await login(client, "ownerp3@example.com"))
    other = bearer(await login(client, "outsiderp3@example.com"))
    created = await client.post("/api/v1/chat/conversations", json={"title":"Private"}, headers=owner)
    assert created.status_code == 201
    identifier = created.json()["id"]
    response = await client.get(f"/api/v1/chat/conversations/{identifier}", headers=other)
    assert response.status_code == 404
    response = await client.get(f"/api/v1/chat/conversations/{identifier}/stream", headers=other)
    assert response.status_code == 404
