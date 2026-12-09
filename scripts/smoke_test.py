"""Simple readiness verification against an already running backend."""
import os
import urllib.request

base = os.getenv('BACKEND_URL', 'http://127.0.0.1:8000')
for path in ['/api/v1/health/live', '/openapi.json']:
    with urllib.request.urlopen(base + path, timeout=10) as response:
        assert response.status == 200, (path, response.status)
        print(f'OK {path} {response.status}')
