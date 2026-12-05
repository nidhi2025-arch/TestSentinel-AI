# API reference

Current routes include `GET /`, `/health`, `/ready`, `/api/v1/system/info`; `POST /api/v1/analysis`; `GET /api/v1/runs/{run_id}`; synthetic `POST /api/v1/demo/accounts` and `/api/v1/demo/transfers`; `GET /api/v1/knowledge/search?q=...`; `POST /api/v1/knowledge/documents`; `POST /api/v1/workflows`; `GET /api/v1/workflows/{run_id}/events`; `POST /api/v1/approvals`; `POST /api/v1/approvals/{approval_id}/consume`; `GET /api/v1/evaluations`; `POST /api/v1/evaluations/benchmark`; `GET /api/v1/audit`, and `GET /api/v1/reports/{run_id}`. Swagger is served at `/docs`.

Workflow routes use seven deterministic bounded agents and persist checkpoint events. Approval creation requires a matching `X-Reviewer-ID` header; approval consumption is expiring and single-use, and still does not authorize code execution. Execution endpoint is intentionally absent.
