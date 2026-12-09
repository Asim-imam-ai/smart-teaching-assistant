"""Frontend integration contracts that do not require external model services."""
from app.main import app
from app.api.routes.auth import set_csrf_cookie
from fastapi import Response


def test_frontend_endpoints_are_registered():
    paths={(route.path, method) for route in app.routes for method in (route.methods or set())}
    for endpoint in [
        ("/api/v1/assessments", "GET"),
        ("/api/v1/organizations/me/memberships", "GET"),
        ("/api/v1/assessments/generate", "POST"),
        ("/api/v1/chat/conversations", "POST"),
        ("/api/v1/students/me/progress", "GET"),
        ("/api/v1/documents/extract-topics", "POST"),
    ]:
        assert endpoint in paths


def test_csrf_cookie_can_be_read_by_frontend_after_reload(monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), "cookie_secure", False)
    res = Response()
    set_csrf_cookie(res, "random-csrf-token")
    cookie=res.headers['set-cookie']
    assert "sta_csrf=random-csrf-token" in cookie
    assert "path=/" in cookie.lower()
    assert "httponly" not in cookie.lower()
