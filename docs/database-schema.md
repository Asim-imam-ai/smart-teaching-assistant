# Database model

The app uses three Alembic migrations: Phase 1 users/institutions/courses/topics, Phase 2 document/assessment records, and Phase 3 conversations/progress/approvals. Do not use ORM metadata.create_all against production; run `uv run alembic upgrade head` on a managed PostgreSQL database.

Key ownership constraints are validated in the service layer: student-owned topics, authorized document retrieval, conversation ownership and approved course assessments. Operational DB roles should have only the privileges required by the app. Preserve regular backups and practice restores.
