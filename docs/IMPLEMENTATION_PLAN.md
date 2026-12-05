# Approved Phase 0 implementation plan

TestSentinel AI is a synthetic banking quality engineering accelerator. It will analyze requirements, retrieve source evidence, design traceable tests, generate reviewed automation, execute only approved scripts in an isolated environment, analyze defects, evaluate output quality, and report audit evidence.

## Architecture

FastAPI provides the API; Streamlit provides the dashboard; SQLAlchemy and SQLite persist run metadata and audit records. LangGraph coordinates typed agent state. A provider gateway supports deterministic mock, optional GPT, Claude, and Ollama. RAG uses FAISS with SQLite metadata and source IDs. MCP exposes only allow-listed tools. Generated code is untrusted and may run only after hash-bound human approval in a restricted container.

```mermaid
flowchart LR
  UI[Streamlit dashboard] --> API[FastAPI service]
  API --> G[LangGraph orchestration]
  G --> Analyst[Requirement analyst]
  G --> Knowledge[Knowledge retrieval]
  G --> Designer[Test designer]
  G --> Automation[Test automation]
  G --> Reviewer[Quality reviewer]
  G --> Defects[Defect intelligence]
  G --> Reports[Report generation]
  G --> Models[Mock or optional GPT Claude Ollama]
  Knowledge --> RAG[Retrieval augmented generation]
  RAG --> Index[FAISS vector index]
  RAG --> DB[(SQLite metadata)]
  G --> MCP[Allow-listed MCP tools]
  Reviewer --> Approval[Human approval]
  Approval --> Safety[Execution disabled pending isolation]
  API --> DB
```

## Functional scope

Requirement classification; evidence retrieval; positive, negative, boundary, security, and regression scenario generation; Pytest generation; review and hallucination checks; approval; isolated execution; defect analysis; traceability; MCP; monitoring; reports. Phase 1 implements only the application foundation and does not claim these later capabilities are functional.

## Nonfunctional and security requirements

Use synthetic data only; do not commit secrets; redact credentials; validate structured outputs; record provider and prompt versions; bound tokens, retries, and loops; isolate code execution; enforce project scoping; require hash-bound approval; report limitations and measured outcomes honestly.

## Data and evaluation

SQLite entities are planned for projects, documents/chunks, requirements, scenarios, artifacts, workflow runs/events, approvals, execution results, defects, evaluations, and reports. Evaluation uses versioned fixed cases for coverage, evidence retrieval, grounding, unsupported claims, seeded defects, safety, latency, and token usage. Do not publish unmeasured scores.

## Roadmap and gates

0 Planning (approved); 1 foundation (current); 2 synthetic banking API and seeded defects; 3 model gateway and prompts; 4 RAG; 5 LangGraph agents; 6 test automation; 7 security and approval; 8 MCP; 9 evaluation and observability; 10 dashboard; 11 integration and deployment; 12 documentation and portfolio review. Each phase requires its own approval before the next begins.

## Phase 1 acceptance

Dedicated repository; local configuration; FastAPI health/readiness/info; SQLite connectivity; Streamlit backend status; tests and lint; docs; no unrelated project changes. Python availability is currently blocked for this shell because the existing `.venv` points to an inaccessible global interpreter; see `ENVIRONMENT_SETUP.md`.
