# Operations runbook

## Normal operation
Check `/api/v1/health/live` (liveness), `/api/v1/health/ready` (database), Redis queue health, worker logs, and ingestion/assessment processing states. Set alerts on repeated failures and elevated response latency.

## Provider outage
Stop accepting expensive new jobs when OpenAI/Pinecone are unavailable. Existing job state is persisted in PostgreSQL. Do not expose API keys or stack traces to the browser. Failed ingestion/assessment records have retry endpoints.

## Recovery
Restore PostgreSQL from a tested snapshot; reconcile R2 object keys and Pinecone vectors. Validate organization-scoped document retrieval after restoring.

## Security incident
Revoke sessions, rotate credentials and JWT keys in a coordinated manner, review audit events, notify responsible staff and follow the applicable incident response policy.

## Known implementation limits
This phase delivers a functional interface, not a security certification. Load, malware-scanning, model-quality, true streaming, and multi-region recovery require additional infrastructure and tests.
