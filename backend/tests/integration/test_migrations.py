"""Verify that the migration is executable independently of ORM create_all."""
import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine, inspect


def test_initial_migration_builds_schema(tmp_path: Path):
    database_path = tmp_path / "migration.sqlite"
    backend_root = Path(__file__).resolve().parents[2]
    environment = os.environ.copy()
    environment["DATABASE_URL"] = f"sqlite+aiosqlite:///{database_path.as_posix()}"
    environment["APP_ENV"] = "test"
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=backend_root,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    engine = create_engine(f"sqlite:///{database_path.as_posix()}")
    try:
        tables = set(inspect(engine).get_table_names())
        assert {"users", "organizations", "organization_members", "courses", "enrollments",
                "topic_submissions", "auth_sessions", "audit_events"} <= tables
    finally:
        engine.dispose()
