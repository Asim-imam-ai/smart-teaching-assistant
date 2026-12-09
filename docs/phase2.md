# Phase 2 implementation

Features: authenticated private/course document uploads; R2 storage; Redis + ARQ ingestion worker;
OpenAI embeddings; Pinecone retrieval with DB ownership checks; structured AI-generated assessments;
5–20 MCQs, exactly 3 short and 1 long answer; deterministic MCQ scoring; written-answer review.

## Configuration
Run `uv lock && uv sync` in `backend/`. Copy `.env.example` to `.env` in the project root.
Provide Neon PostgreSQL, OpenAI, Pinecone, Cloudflare R2 and Redis credentials.
Create a Pinecone **dense** index with dimension 1536 and cosine distance for `text-embedding-3-small`.
Do not reuse an index with mismatched dimension or embedding model. Keep all keys out of Git.
Run `uv run alembic upgrade head` from backend; start API with
`uv run uvicorn app.main:app --reload` and worker with `uv run arq workers.main.WorkerSettings`.

## Workflow
1. POST `/api/v1/topics` using the authenticated student account.
2. Optional: POST `/api/v1/documents/extract-topics` (text/PDF/DOCX) to preview headings.
3. Optional: POST `/api/v1/documents` multipart form and poll `/api/v1/ingestion-jobs/{job_id}`.
4. POST `/api/v1/assessments/generate` with `topic_submission_id` and mode.
   For document_grounded mode, also submit authorized `document_ids`.
5. Poll GET `/api/v1/assessments/{id}` until status `completed` or `failed`.
6. GET `/api/v1/assessments/{id}/study` **only when the user chooses to reveal answers**.
7. POST `/api/v1/assessments/{id}/attempts`, then POST `/api/v1/attempts/{id}/submit`.
8. GET `/api/v1/attempts/{id}/results` after submission.

## Operational boundaries
The same application package serves both API and separate worker. ARQ must be available before
upload or assessment generation. HTTP calls do not synchronously run LLMs. Processing errors are
logged on the worker. Production needs managed secrets, service monitoring, retry/reconciliation
operations, malware scanning and data retention policies. This is an implementation, not a claim
that external services have been tested in a deployed environment.

## Recovery
POST `/api/v1/documents/{id}/retry` queues another indexing attempt for a failed document.
POST `/api/v1/assessments/{id}/retry` queues another generation attempt for a failed assessment.
A repeated DELETE request by the owner retries partial R2/vector deletion after access has already been revoked.
