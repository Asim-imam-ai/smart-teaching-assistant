# Smart Teaching Assistant

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 19](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agentic%20Workflows-1C3C3C)](https://www.langchain.com/langgraph)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL%20%2F%20Neon-Async-4169E1?logo=postgresql&logoColor=white)](https://neon.tech/)
[![Redis](https://img.shields.io/badge/Redis%20%2B%20ARQ-Task%20Queue-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![Pinecone](https://img.shields.io/badge/Pinecone-Vector%20DB-000000)](https://www.pinecone.io/)
[![Cloudflare R2](https://img.shields.io/badge/Cloudflare%20R2-Object%20Storage-F38020?logo=cloudflare&logoColor=white)](https://www.cloudflare.com/developer-platform/r2/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

An open-source, production-oriented AI educational platform for **document-grounded assessment generation**, **RAG-powered AI tutoring**, **automated MCQ grading**, and **student mastery tracking**.

---

## Key Features

- **Multi-Tenant Authentication & RBAC**: RS256 JWT access tokens (`PyJWT`), Argon2 password hashing (`argon2-cffi`), HTTP-only rotating refresh cookies, CSRF double-submit protection, server-side session revocation, and `admin` / `teacher` / `student` role enforcement across organizations and courses.
- **Document Ingestion & RAG Grounding**: Upload `PDF`, `DOCX`, and `TXT` reference materials to **Cloudflare R2**, extract and chunk text (`pypdf`, `python-docx`, `langchain-text-splitters`), generate OpenAI embeddings, and index vectors into tenant-isolated **Pinecone** namespaces via **Redis + ARQ** workers.
- **Exact-Count, Citation-Enforced Assessment Generation**: Generates **5–20 MCQs**, **3 conceptual short-answer questions**, and **1 long-answer question** with model answers and marking points. Enforces exact question counts via deterministic reconciliation + targeted completion, and enforces valid document citations at the OpenAI JSON-schema `enum` level plus strict backend validation.
- **Multilingual Support (English & Urdu)**: Full assessment generation in **English** (`en`) and **Urdu** (`ur`, اردو script) while preserving verifiable document-chunk citations even when reference PDFs are in English.
- **Practice & Study Modes**: Answer-hidden practice mode with deterministic MCQ grading, plus an explicit study mode revealing model answers, explanations, and source chunk citations.
- **RAG AI Tutor with Durable Checkpointing**: Multi-turn conversational tutor orchestrated by **LangGraph** and persisted via `AsyncPostgresSaver` (`psycopg` + `psycopg_pool`) with AES-encrypted checkpoints (`pycryptodome`), pool health checks, TCP keepalives, and transient retry recovery.
- **Learning Progress & Teacher Approvals**: Topic-level mastery scoring, adaptive difficulty recommendations, and teacher approval workflows for course assessments.

---

## Technology Stack

| Layer | Technologies Used | Purpose |
| :--- | :--- | :--- |
| **Backend API** | Python 3.12+, FastAPI, Uvicorn, Pydantic v2, `uv` | Async REST API, strict schema validation, dependency injection |
| **AI & Agents** | OpenAI API (Structured Outputs & Embeddings), LangGraph, LangSmith | Multi-step planning, verification, repair, and RAG tutor workflows |
| **Primary Database** | PostgreSQL / Neon, SQLAlchemy 2 (Async), `asyncpg`, Alembic | Relational data, migrations, and async session management |
| **Checkpointing** | `psycopg[binary,pool]`, `langgraph-checkpoint-postgres`, `pycryptodome` | Durable, AES-encrypted LangGraph conversation state |
| **Vector Search** | Pinecone | Serverless cosine similarity search with tenant/owner namespaces |
| **Object Storage** | Cloudflare R2 (`boto3` S3-compatible client) | Private storage for uploaded PDF, DOCX, and TXT documents |
| **Queue & Workers** | Redis (via Docker), ARQ (`arq`) | Asynchronous document indexing & assessment generation jobs |
| **Document Parsing** | `pypdf`, `python-docx`, `langchain-text-splitters` | Text extraction, page tracking, and chunking |
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS, TanStack Query, React Router, Lucide | Responsive SPA for students, teachers, and admins |
| **Security** | `PyJWT[crypto]`, `argon2-cffi`, Rotating Refresh Cookies, CSRF | End-to-end auth, session revocation, and tenant isolation |
| **Containers & Proxy** | Docker, Nginx (`frontend/nginx.conf.template`) | Containerized backend API/worker and static frontend serving |
| **Testing & Quality** | Pytest, `pytest-asyncio`, `httpx`, `aiosqlite`, Ruff, Vitest, Playwright | Unit, agent, integration, security, and E2E verification |

---

## Architecture

```mermaid
flowchart LR
    Client["React 19 + Vite SPA\n(localhost:5173)"] -->|"REST /api/v1\nBearer + Refresh Cookie"| API["FastAPI Backend\n(app.main)"]
    API -->|"SQLAlchemy Async\n(asyncpg)"| PG["PostgreSQL / Neon\n+ LangGraph Checkpoints (psycopg_pool)"]
    API -->|"Enqueue Jobs"| Redis["Redis (Docker)\n+ ARQ Worker"]
    API -->|"Private Documents"| R2["Cloudflare R2\n(boto3)"]
    API -->|"Vector Retrieval"| Pinecone["Pinecone\n(Serverless Index)"]
    API -->|"Structured Outputs & Embeddings"| OpenAI["OpenAI API"]
    Redis -->|"ingest_document &\ngenerate_assessment_task"| PG
    Redis --> R2
    Redis --> Pinecone
    Redis --> OpenAI
```

### Architectural Boundaries

- **Client (`frontend/src/`)**: Communicates exclusively through `/api/v1` using memory-held access tokens and HTTP-only refresh cookies. User documents are never sent directly from browser code to OpenAI.
- **API & Services (`backend/app/api/`, `backend/app/services/`)**: Enforce organization, course, document, and answer-key permissions before any retrieval or LLM invocation.
- **Workers (`backend/workers/`)**: Execute `ingest_document` and `generate_assessment_task` asynchronously via Redis/ARQ and persist status transitions (`queued` → `processing` → `completed`/`failed`) in PostgreSQL.
- **Agent Workflows (`backend/app/agents/`)**: LangGraph graphs orchestrate topic normalization, assessment planning, context retrieval, structured generation, verification, repair, and RAG tutoring.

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
├── docs/                     # Application UI screenshots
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
- **Docker** (for running Redis locally and building production containers)
- **PostgreSQL** (or [Neon](https://neon.tech/))
- **OpenAI**, **Pinecone**, and **Cloudflare R2** accounts/credentials

### 1. Start Redis via Docker

```powershell
docker run -d --name sta-redis -p 6379:6379 redis:7-alpine
```

Verify Redis is running:

```powershell
docker exec sta-redis redis-cli ping
# Expected output: PONG
```

### 2. Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Edit `.env` with your credentials:
- **PostgreSQL / Neon**: `DATABASE_URL` (e.g., `postgresql+asyncpg://...`)
- **Redis**: `REDIS_URL=redis://localhost:6379/0`
- **OpenAI**: `OPENAI_API_KEY`, `OPENAI_CHAT_MODEL`, `OPENAI_EMBEDDING_MODEL`
- **Pinecone**: `PINECONE_API_KEY`, `PINECONE_INDEX_NAME` (1536-dim cosine index)
- **Cloudflare R2**: `R2_ENDPOINT_URL`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`
- **LangGraph Checkpointer**: `LANGGRAPH_CHECKPOINT_ENABLED=true`, `LANGGRAPH_AES_KEY` (base64-encoded 32-byte key)
- **Local Dev Cookies**: `COOKIE_SECURE=false` (set `true` in HTTPS production)

### 3. Backend & Worker Setup (PowerShell)

```powershell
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

### 4. Frontend Setup

```powershell
cd frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:5173` (or `http://127.0.0.1:5173` matching `FRONTEND_URL`).

### 5. Provisioning an Admin User

```powershell
cd backend
uv run python -m app.cli promote-admin --email admin@example.org
```

---

## Docker Builds

Build the backend API/worker image and the Nginx-served frontend image:

```powershell
# Backend image
docker build -t smart-teaching-assistant-backend -f backend/Dockerfile backend

# Frontend image
docker build -t smart-teaching-assistant-frontend -f frontend/Dockerfile frontend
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

## Security Notes

- All OpenAI, Pinecone, Cloudflare R2, PostgreSQL, and JWT signing credentials remain server-side; never expose secrets in `VITE_*` variables or commit `.env` / `backend/secrets/`.
- Set `COOKIE_SECURE=true` and serve over HTTPS in production.
- AI-generated assessments and tutor responses should be reviewed by educators before high-stakes classroom use.

---

## Contributing

Contributions, issues, and feature requests are welcome! Feel free to open an issue or submit a pull request.
