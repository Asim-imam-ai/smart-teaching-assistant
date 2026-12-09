# Deployment without CI/CD or Docker Compose

## Prerequisites

- Neon PostgreSQL: production database using asyncpg and TLS.
- Redis: reachable by both API and worker.
- OpenAI, Pinecone (1536 dimensional index, cosine), R2 private storage, optional LangSmith.
- RSA access-token keypair generated with `uv run python -m app.cli generate-keys`; manage keys securely outside the container.
- Configure root `.env` with `APP_ENV=production`, `COOKIE_SECURE=true`, `FRONTEND_URL=https://your-site.example`, `DATABASE_URL`, and secrets.

## Startup

1. Apply `uv run alembic upgrade head` from backend before application traffic.
2. Run FastAPI using `uv run uvicorn app.main:app --host 0.0.0.0 --port 8000`.
3. Run `uv run arq workers.main.WorkerSettings` in a separate worker process.
4. Build frontend: `npm install` once to generate package-lock.json, commit the lockfile, then `npm ci && npm run build` on subsequent builds.
5. Serve `frontend/dist` with Nginx, route `/api/` to FastAPI, and serve `/index.html` for other unknown paths.
6. Configure HTTPS at a trusted proxy and ensure the frontend/backend are same-origin through `/api/v1` for refresh cookies.

Dockerfiles for backend and frontend are included. There is no compose file and no CI/CD workflow. The backend container does not manage Redis, Neon, or secrets.

## Important caveats

- Do not put API keys into `VITE_*` environment variables.
- `GET /chat/conversations/{id}/stream` currently replays saved messages; it is not model-token streaming.
- The assessment POST returns `202` and requires the ARQ worker; the client polls the status.
- Exported grades for short/long questions are not automatic.
- Check application logs and LangSmith traces with sensitive data redacted.
- In production, set strong egress controls, rate limits, and malware scanning for uploads before admitting public traffic.
