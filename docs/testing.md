# Test and verification notes

## Checked in the development container

- Python syntax compilation of all application modules, migration scripts, and tests: passed.
- Import of FastAPI application and SQLAlchemy metadata: passed.
- `pytest tests/unit tests/integration/test_migrations.py`: 7 passed.
- `alembic upgrade head` against a temporary SQLite database: passed.
- `alembic check` against that migrated database: no new upgrade operations detected.
- Manual HTTP smoke run using an isolated synchronous SQLite-backed adapter in place of `AsyncSession`: passed registration, login, roles, organization/member creation, course creation, enrollment checks, owner-only topics, course listing isolation, cookie/CSRF refresh, logout, and revocation.

## Not checked in the development container

- Complete `pytest` suite with native `AsyncSession` against `aiosqlite` or PostgreSQL: network access prevented installing aiosqlite and asyncpg.
- Neon PostgreSQL integration: requires a real database connection.
- `uv.lock` generation: dependency registry was unavailable; run `uv lock` on your connected development machine. Do not commit a fake/placeholder lock file.
- Real deployment and load testing: not performed.

## Run after installing project dependencies

```powershell
cd backend
uv lock
uv sync
uv run pytest -q
uv run alembic upgrade head
uv run alembic check
uv run uvicorn app.main:app --reload
```

Use a temporary, isolated database for test or rehearsal migrations; never point automated destructive tests at Neon production.
