# Smart Teaching Assistant

An AI-powered educational platform for topic-based and document-grounded assessment generation, interactive RAG tutoring, automated MCQ grading, and mastery tracking.

Built with **FastAPI**, **SQLAlchemy (Async) + PostgreSQL/Neon**, **LangGraph**, **OpenAI Structured Outputs**, **Pinecone**, **Redis + ARQ**, **Cloudflare R2**, and **React + TypeScript + Vite + Tailwind CSS**.

---

## Key Features

- **Authentication & Multi-Tenant RBAC**: JWT access tokens, rotating refresh cookies, CSRF protection, server-side session revocation, and role-based access (`admin`, `teacher`, `student`) across organizations and courses.
- **Document Ingestion & RAG Grounding**: Private and course-scoped `PDF`, `DOCX`, and `TXT` uploads stored in Cloudflare R2, chunked and embedded via OpenAI, and indexed into tenant-isolated Pinecone namespaces via ARQ background workers.
- **Reliable Assessment Generation**: Generates **5–20 MCQs**, **3 conceptual short-answer questions**, and **1 long-answer question** with model answers and marking points. Enforces exact counts via deterministic reconciliation + targeted completion, and enforces document citations at the OpenAI JSON-schema `enum` level plus strict application-level validation.
- **Multilingual Support (English & Urdu)**: Supports full assessment generation in **English** (`en`) and **Urdu** (`ur`, اردو script) while preserving strict document-chunk citations even when source PDFs are in English.
- **Study & Practice Modes**: Answer-hidden practice mode with deterministic MCQ grading, plus an explicit study mode revealing model answers, explanations, and source citations.
- **RAG AI Tutor**: Multi-turn conversational tutor backed by LangGraph and `AsyncPostgresSaver` checkpointing with connection pool health checks, keepalives, and transient retry recovery.
- **Learning Progress & Approvals**: Per-topic mastery scoring, adaptive difficulty recommendations, and teacher approval workflows for course assessments.

---

## Architecture

```mermaid
flowchart LR
    Client["React + Vite SPA\n(localhost:5173)"] -->|"REST /api/v1\nBearer + Refresh Cookie"| API["FastAPI Backend\n(app.main)"]
    API -->|"SQLAlchemy Async"| PG["PostgreSQL / Neon\n+ LangGraph Checkpoints"]
    API -->|"Enqueue Jobs"| Redis["Redis + ARQ Worker\n(workers.main)"]
    API -->|"Object Storage"| R2["Cloudflare R2"]
    API -->|"Vector Search"| Pinecone["Pinecone"]
    API -->|"Structured Outputs & Embeddings"| OpenAI["OpenAI API"]
    Redis -->|"Ingest Docs & Generate Assessments"| PG
    Redis --> R2
    Redis --> Pinecone
    Redis --> OpenAI
```

### Architectural Boundaries

- **Frontend (`frontend/src/`)**: Communicates exclusively through `/api/v1` using memory-held access tokens and HTTP-only refresh cookies. User documents are never sent directly from browser code to OpenAI.
- **Backend API (`backend/app/api/`, `backend/app/services/`)**: Enforces tenant, course, document, and answer-key authorization before any retrieval or LLM call.
- **Workers (`backend/workers/`)**: Process document ingestion (`ingest_document`) and assessment generation (`generate_assessment_task`) asynchronously and persist status transitions (`queued` → `processing` → `completed`/`failed`) in PostgreSQL.
- **Agents (`backend/app/agents/`)**: LangGraph workflows orchestrate topic normalization, assessment planning, context retrieval, structured generation, verification, bounded repair, and RAG tutoring.

---

## Core Workflows

### 1. Document Ingestion & Grounded Assessment Flow

```mermaid
flowchart TD
    Upload["Upload PDF/DOCX/TXT\nPOST /api/v1/documents"] --> R2["Store in Cloudflare R2\nCreate Document + IngestionJob"]
    R2 --> Worker["ARQ Worker: ingest_document"]
    Worker --> Extract["Extract & Chunk Text\nEmbed via OpenAI"]
    Extract --> Index["Upsert Vectors to Pinecone\nMark Document 'indexed'"]
    Index --> Select["User Selects Indexed Docs\non /generate"]
    Select --> Gen["POST /api/v1/assessments/generate\nARQ: generate_assessment_task"]
    Gen --> Retrieve["Retrieve Top-K Chunks\nfrom Pinecone"]
    Retrieve --> LLM["OpenAI Structured Output\n(chunk_id enum + language rules)"]
    LLM --> Reconcile["Reconcile Exact Counts &\nValidate Citations"]
    Reconcile --> Save["Persist Questions, AnswerKeys,\nand QuestionSources in PostgreSQL"]
```

### 2. RAG AI Tutor Flow

```mermaid
flowchart LR
    UserMsg["POST /api/v1/chat/conversations/{id}/messages"] --> Auth["Verify Conversation & Document Access"]
    Auth --> Search["Semantic Search in Pinecone\n(Authorized Document IDs)"]
    Search --> Graph["LangGraph Tutor Graph\n(AsyncPostgresSaver Checkpointer)"]
    Graph -->|"Pool health check + retry on transient PG abort"| Persist["Commit User & Assistant Messages\nReturn Answer + Citations"]
```

---

## Folder Structure

```text
smart-teaching-assistant/
├── backend/
│   ├── app/
│   │   ├── agents/           # LangGraph graphs, nodes, prompts, routing, state, tools
│   │   ├── api/              # FastAPI dependencies, router, SSE streaming, route handlers
│   │   ├── approvals/        # Course assessment approval domain logic
│   │   ├── assessment/       # Blueprint, generator, grader, schemas, validator, prompts
│   │   ├── core/             # Config, constants, exceptions, logging, security
│   │   ├── db/               # SQLAlchemy models, repositories, async session/engine
│   │   ├── ingestion/        # File validation, chunking, extraction, ARQ job enqueueing
│   │   ├── learning/         # Mastery scoring, adaptation, recommendations
│   │   ├── memory/           # AsyncPostgresSaver checkpointer & conversation windowing
│   │   ├── observability/    # Optional LangSmith tracing setup
│   │   ├── providers/        # OpenAI, Pinecone, embeddings, Cloudflare R2 clients
│   │   ├── retrieval/        # Access filters, semantic search, context builder, citations
│   │   ├── schemas/          # Pydantic request/response contracts
│   │   ├── services/         # Business logic & transaction boundaries
│   │   ├── cli.py            # Admin & key-generation CLI commands
│   │   └── main.py           # FastAPI app factory & lifespan
│   ├── evaluations/          # Retrieval, groundedness, and assessment evaluation scripts
│   ├── migrations/           # Alembic database migrations
│   ├── tests/                # Unit, agent, integration, and security test suites
│   ├── workers/              # ARQ worker entrypoint and background tasks
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/
│   ├── src/
│   │   ├── app/              # Router and React Query / Auth providers
│   │   ├── components/       # Shared UI primitives & layout shell
│   │   ├── features/         # Auth, courses, topic-upload, assessments, tutor, progress, admin
│   │   ├── lib/              # API client, auth session, utilities
│   │   ├── styles/           # Tailwind CSS entrypoints
│   │   └── types/            # Shared TypeScript interfaces
│   ├── tests/                # Vitest unit tests & Playwright E2E tests
│   ├── Dockerfile
│   ├── nginx.conf.template
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.ts
├── docs/                     # Architecture, API, deployment, security, runbook & screenshots
├── scripts/                  # Bootstrap and smoke test scripts
├── .dockerignore
├── .env.example
├── .gitignore
└── README.md
```

---

## Screenshots

### Account Registration
![Account Registration](docs/Screenshot%20(3578).png)

### Topic & Syllabus Extraction
![Topic and Syllabus Extraction](docs/Screenshot%20(3579).png)

### Document Upload, Indexing & Grounded Selection
![Document Upload and Grounded Selection](docs/Screenshot%20(3584).png)

### Interactive Practice Mode
![Interactive Practice Mode](docs/Screenshot%20(3580).png)

### Automated Grading & Results
![Automated Grading and Results](docs/Screenshot%20(3582).png)

### Multilingual Assessment Generation (Urdu / اردو)
![Urdu Language Assessment](docs/Screenshot%20(3590).png)

### Learning Progress & Mastery Recommendations
![Learning Progress and Recommendations](docs/Screenshot%20(3588).png)

### RAG AI Tutor Chat
![AI Tutor Chat](docs/Screenshot%20(3592).png)

---

## Getting Started

### Prerequisites

- **Python** 3.12–3.13 and **uv**
- **Node.js** 22+ and **npm**
- **PostgreSQL** (or Neon)
- **Redis**
- **OpenAI**, **Pinecone**, and **Cloudflare R2** accounts/credentials

### 1. Backend Setup (PowerShell)

```powershell
Copy-Item .env.example .env
# Edit .env with your database, Redis, OpenAI, Pinecone, R2, and LANGGRAPH_AES_KEY values.
# Set COOKIE_SECURE=false only for local development.

cd backend
uv sync
uv run python -m app.cli generate-keys
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

In a second terminal inside `backend/`, start the ARQ background worker:

```powershell
uv run arq workers.main.WorkerSettings
```

### 2. Frontend Setup

```powershell
cd frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:5173` (or `http://127.0.0.1:5173` matching `FRONTEND_URL`).

### 3. Provisioning an Admin User

```powershell
cd backend
uv run python -m app.cli promote-admin --email admin@example.org
```

---

## Testing

```powershell
# Backend unit & agent tests
cd backend
.\.venv\Scripts\python.exe -m pytest tests/unit tests/agent -v

# Frontend unit tests & production build
cd ../frontend
npx vitest run tests/unit
npm run build
```

---

## Security & Documentation

- All OpenAI, Pinecone, R2, PostgreSQL, and JWT signing credentials remain server-side; never expose secrets in `VITE_*` variables or commit `.env` / `backend/secrets/`.
- Set `COOKIE_SECURE=true` and serve over HTTPS in production.
- Detailed guides: [Architecture](docs/architecture.md), [API](docs/api.md), [Agent Workflows](docs/agent-workflows.md), [Database Schema](docs/database-schema.md), [Deployment](docs/deployment.md), [Runbook](docs/runbook.md), [Security](docs/security.md), and [Testing](docs/testing.md).
