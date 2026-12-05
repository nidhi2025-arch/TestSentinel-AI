# TestSentinel AI

TestSentinel AI is a synthetic-domain, mock-first quality-engineering accelerator. It converts requirements into evidence-linked test scenarios, a structured test specification, security review findings, deterministic evaluation metrics, and auditable workflow events.

**Synthetic data only.** The banking API and knowledge corpus are fictional engineering fixtures, not real banking, customer, payment, or production data.

## Implemented

- FastAPI backend with workflow, knowledge, approvals, audit, reports, and evaluation APIs.
- Streamlit dashboard connected to the backend.
- Seven bounded agents: requirement classifier, evidence retriever, test designer, automation generator, security reviewer, defect analyst, and report builder.
- SQLite persistence for runs, evaluations, approvals, audit events, workflow checkpoints, and ingested knowledge chunks.
- Bounded TXT/Markdown/JSON ingestion with deterministic keyword retrieval and optional persistent FAISS/SentenceTransformer indexing.
- HMAC artifact binding, reviewer identity matching, expiry, and single-use approval consumption.
- Authenticated read-only MCP knowledge search with audit records.
- Fail-closed generated-code execution policy. No generated test code is executed.
- Synthetic banking transfer domain with balance, currency, idempotency, active-account, and daily-limit validation.
- GitHub Actions CI for Ruff and Pytest.

## Architecture

```mermaid
flowchart LR
  UI[Streamlit dashboard] --> API[FastAPI]
  API --> W[Seven-agent bounded workflow]
  W --> C[Classifier] --> R[Evidence retriever] --> D[Test designer]
  D --> A[Structured artifact] --> S[Security reviewer]
  S --> F[Defect analyst] --> P[Report builder]
  R --> K[(SQLite chunks + optional FAISS)]
  API --> DB[(SQLite runs, approvals, audit, evaluations)]
  API --> M[MCP read-only knowledge tool]
  S --> H[Hash-bound human approval]
  H -. execution remains disabled .-> X[Isolated runner not enabled]
```

## Layout

```text
app/main.py                  FastAPI routes and lifecycle
app/agents/workflow.py       Seven bounded deterministic agents
app/rag/                     Persistent ingestion, FAISS and keyword retrieval
app/services/                Pipeline, knowledge, runs and metrics
app/database/                SQLAlchemy models and SQLite utilities
app/security/                Artifact hashing and approval signatures
app/mcp/                     Authenticated read-only MCP boundary
app/demo_application/        Synthetic banking domain
app/providers/               Mock and optional model adapters
app/execution/               Fail-closed execution policy
frontend/app.py              Streamlit command center
tests/                       Unit and integration tests
docs/                        Architecture, API, security and deployment docs
.github/workflows/ci.yml     GitHub Actions quality gate
Dockerfile                   Non-root API image
docker-compose.yml           Local API/UI composition
```

## Local Setup

Requires Python 3.11 or 3.12.

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install --upgrade pip
.\\.venv\\Scripts\\python.exe -m pip install -e ".[dev]"
Copy-Item .env.example .env
.\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload
```

In a second terminal:

```powershell
.\\.venv\\Scripts\\python.exe -m streamlit run frontend/app.py
```

API: `http://127.0.0.1:8000`  |  Swagger: `http://127.0.0.1:8000/docs`  |  Dashboard: `http://localhost:8501`

## Persistent FAISS

The default install uses persistent SQLite chunks and deterministic keyword retrieval. To enable FAISS and SentenceTransformer embeddings:

```powershell
.\\.venv\\Scripts\\python.exe -m pip install -e ".[dev,ai]"
```

Uploading a bounded UTF-8 TXT, Markdown, or JSON document stores chunks in SQLite and rebuilds `data/rag_index/metadata.json`. When optional AI dependencies and the embedding model are available, it also writes `data/rag_index/knowledge.faiss`. The index directory is ignored by Git.

## Seven-Agent Workflow

`POST /api/v1/workflows` returns classification, evidence, four scenario categories, a non-executable `testsentinel.test-spec.v1` artifact, security review, deterministic metrics, fail-closed defect status, and the seven-agent trace. Checkpoints are persisted in `workflow_events` and available at `GET /api/v1/workflows/{run_id}/events`.

No agent executes shell commands, imports generated code, or claims runtime test outcomes.

## Approval and MCP Security

Approval requests require an artifact, decision, reviewer, and matching `X-Reviewer-ID` header. HMAC signatures bind the artifact hash, operation, expiry, and nonce. Approved records can be consumed once at `POST /api/v1/approvals/{approval_id}/consume`; consumption still reports `execution: disabled`.

MCP exposes only read-only knowledge search. Calls require `caller_id` and `MCP_SHARED_SECRET`, and each call writes an audit event. Arbitrary filesystem and shell tools are not exposed.

## Synthetic Banking Demo

The fictional banking API validates currency, positive amounts, active accounts, sufficient funds, daily limits, and idempotency. Seeded defects are opt-in through `SEEDED_DEFECTS_ENABLED=true`; safe behavior is the default.

## Testing

```powershell
.\\.venv\\Scripts\\python.exe -m ruff check .
.\\.venv\\Scripts\\python.exe -m pytest -v
```

The CI workflow runs the same checks on Python 3.12. Run them in a working Python environment before publishing test claims.

## Docker

The API image runs as a non-root user. Compose uses a persistent data volume, loopback-bound ports, read-only containers, dropped capabilities, and disabled generated execution.

```powershell
docker compose up --build
```

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). A public deployment needs persistent storage for SQLite and the RAG index, strong `APPROVAL_SECRET` and `MCP_SHARED_SECRET` values, and `ENABLE_TEST_EXECUTION=false`.

`render.yaml` contains a free-plan two-service blueprint for the API and dashboard. Free instances are ephemeral, so use persistent storage or a managed database before treating uploaded knowledge and workflow history as durable.

## Limitations

- Model adapters are optional; the deterministic workflow is the default.
- FAISS is optional; keyword retrieval is the deterministic fallback.
- Reviewer identity is a controlled-demo header, not production IAM.
- Generated test execution is disabled until a separately verified isolated runner exists.
- SQLite is suitable for a portfolio demo, not multi-user production scale.
- Live Kafka, external tracing, and real banking integrations are not implemented.

Never upload real customer, bank, payment, credential, or secret data.
