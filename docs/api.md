# Frontend-facing API contract

- `POST /api/v1/auth/register`, `/login`, `/refresh`, `/logout`; refresh is HTTP-only cookie plus `X-CSRF-Token`. Login and refresh also send a non-HttpOnly `sta_csrf` cookie (same-origin, path `/`) so a browser can recover after reload without exposing the refresh JWT.
- `GET /api/v1/users/me`; `GET/POST /api/v1/organizations`, `GET /api/v1/organizations/me/memberships`, `POST /api/v1/organizations/{id}/members`; `GET/POST /api/v1/courses`, `POST /api/v1/courses/{id}/enrollments`.
- `GET/POST /api/v1/topics` — a topic list is not a document upload.
- `POST /api/v1/documents/extract-topics` (multipart); `GET/POST /api/v1/documents` and `GET /api/v1/ingestion-jobs/{id}`.
- `POST /api/v1/assessments/generate` responds 202; `GET /api/v1/assessments` lists owned assessments; `GET /api/v1/assessments/{id}` polls processing state; `/study` reveals keys only to owner.
- `POST /api/v1/assessments/{id}/attempts`, `POST /api/v1/attempts/{id}/submit`, `GET /api/v1/attempts/{id}/results`.
- `GET/POST /api/v1/chat/conversations`, `POST /api/v1/chat/conversations/{id}/messages`, `GET /api/v1/chat/conversations/{id}/stream` (replay only).
- `GET /api/v1/students/me/progress` and `/recommendations`, `GET/PUT /profile`.
- `GET/POST /api/v1/teacher/assessment-drafts` with `course_id` required for list; approve/reject endpoints operate on review IDs.

Docs at `/docs` when backend is running. Authorization remains server-side; the frontend is not an authorization boundary.
