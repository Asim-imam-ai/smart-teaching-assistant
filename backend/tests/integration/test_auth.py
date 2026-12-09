from tests.conftest import bearer, login, register


async def test_register_login_refresh_logout(client):
    user = await register(client, "new@example.org")
    assert user["platform_role"] == "user"
    login_data = await login(client, "new@example.org")
    me = await client.get("/api/v1/users/me", headers=bearer(login_data))
    assert me.status_code == 200
    assert me.json()["id"] == user["id"]

    missing_csrf = await client.post("/api/v1/auth/refresh")
    assert missing_csrf.status_code == 401

    old_cookie = client.cookies.get("sta_refresh")
    refreshed = await client.post(
        "/api/v1/auth/refresh", headers={"X-CSRF-Token": login_data["csrf_token"]},
    )
    assert refreshed.status_code == 200, refreshed.text
    new_data = refreshed.json()
    assert new_data["access_token"]
    assert old_cookie != client.cookies.get("sta_refresh")

    logout = await client.post(
        "/api/v1/auth/logout",
        headers=bearer(new_data) | {"X-CSRF-Token": new_data["csrf_token"]},
    )
    assert logout.status_code == 200, logout.text
    after_logout = await client.get("/api/v1/users/me", headers=bearer(new_data))
    assert after_logout.status_code == 401


async def test_signup_cannot_grant_admin_role(client):
    response = await client.post("/api/v1/auth/register", json={
        "email": "student@example.org", "display_name": "Some Student",
        "password": "VeryStrongPass123!", "platform_role": "admin",
    })
    assert response.status_code == 422


async def test_unauthenticated_access_is_denied(client):
    response = await client.get("/api/v1/topics")
    assert response.status_code == 401
