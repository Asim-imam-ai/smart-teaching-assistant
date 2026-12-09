# Phase 1 security assumptions

- Public registration **never** grants teacher/admin privileges. Teacher permissions require an administrator-managed organization membership.
- Organization creation is restricted to a locally provisioned platform administrator.
- Access tokens are RS256, short-lived and linked to an active, revocable database session.
- Refresh tokens are high entropy, stored as SHA-256 digests, rotated atomically, scoped to HttpOnly cookies, and paired with a CSRF header token.
- Login throttling, verified email ownership, MFA, password reset, invitations, global session revocation, automated abuse controls and school verification are **not** implemented in Phase 1. Add before public/institutional rollout.
- Use TLS in production, secure cookies, HTTPS frontend, and deployment secrets management.
- Topic submissions are private and only owners can read them. Course-linked submissions require an active enrollment (students) or course teaching/admin rights.
- Resource checks are enforced in backend services, not just in the UI. Database is not exposed to browsers.
- JWT signing key rotation requires an explicit deployment plan. Running `generate-keys --force` invalidates previously issued tokens.
- Audit events cover organization creation, membership addition and enrollment. Add broader auditing before institutional deployment.
- Store no real keys, connection strings, student data, or credentials in Git.
