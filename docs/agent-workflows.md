# Phase 3 agent workflows

- **Assessment**: Phase 2 generator is reused inside LangGraph: normalize → plan → retrieve → generate → validate → (repair ≤2) → finish. Generation runs in the Phase 2 ARQ worker.
- **Tutor**: application checks conversation ownership, enrollment and selected document access before graph execution. The graph generates a response from bounded history and authorized evidence. A `GET .../stream` endpoint replays stored messages as SSE; it is **not** token-level model streaming.
- **Learning**: deterministic MCQ-only mastery, recommendation ranking, and personalized revision suggestions. Written answers require review.
- **Approvals**: teacher submits their own completed course assessment for review. Pending → approved/rejected, with audit event. Only approved course assessments are visible to enrolled students; study answer keys remain restricted to the original author.

## Checkpoints

Database-backed graph checkpoints are optional until configured. Set `LANGGRAPH_CHECKPOINT_ENABLED=true`, supply a PostgreSQL checkpoint URL if different from `DATABASE_URL`, and a secret `LANGGRAPH_AES_KEY`. The tutor thread ID is an internal, ownership-checked conversation UUID. In local tests checkpointing is disabled. Database-stored messages remain the primary record regardless of checkpointer configuration.

## Limits

Maximum 2 repair loops after first generation, 10 document IDs, 12 messages from context, and model request timeouts from Phase 2 provider. Multi-tenant permissions are implemented before retrieval, not by relying on the LLM.
