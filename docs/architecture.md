# Smart Teaching Assistant architecture (Phases 1–4)

## Stack
- React/TypeScript/Vite/Tailwind SPA
- FastAPI REST API with authenticated browser sessions
- PostgreSQL (Neon) and Alembic for state and structured records
- Pinecone for document-vector search, R2 private object storage
- Redis + ARQ worker for indexing and generation
- OpenAI model gateway, LangGraph agent workflows, LangSmith tracing (optional)

## Boundaries
Frontend sends API requests through `/api/v1`, using browser-managed refresh cookies. Python services enforce role, course, document, and tenant permissions. Worker processing is asynchronous and persists statuses to PostgreSQL. Agent graphs plan, verify and repair educational content; they reuse the Phase 2 assessment generator rather than duplicating it. Assessment answer keys are separately stored and only returned from authorized endpoints.

## Client
`src/app` owns navigation and providers. `src/components` supplies UI and application layout. `src/features` owns domain-specific pages, hooks and API helpers. `src/lib` centralizes HTTP and memory-only access-token handling. User-supplied documents are never sent to OpenAI from browser code directly.
