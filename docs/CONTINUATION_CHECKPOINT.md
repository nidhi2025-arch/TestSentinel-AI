# Continuation checkpoint — 2026-12-05

## Current repo state

Implemented source includes FastAPI, SQLite workflow-run persistence, basic Streamlit status dashboard, synthetic in-memory banking model, curated keyword retrieval, optional provider adapter source, optional FAISS/SentenceTransformer query path, four-stage workflow graph, HMAC approval primitive, narrow MCP knowledge tool, simple evaluation helper, Docker files and PowerShell scripts.

## Important boundaries

- Runtime verification is pending on Windows host; Codex sandbox cannot launch the project venv.
- Docker is unverified/unavailable.
- Generated-code execution must remain disabled.
- Mock mode is the default; real model calls require optional provider packages and credentials/local model.
- No claims of passing tests/coverage or measured model quality until actual runs.

## Remaining implementation

1. Persistent document/chunk/index ingestion and hybrid RAG.
2. Seven specialized graph agents, conditional routing, checkpoints and bounded correction.
3. Persistent approval/audit models and approval APIs; integrate approval policy.
4. Scenario-to-safe-template Pytest artifacts, traceability and downloadable reports.
5. MCP authorization and call audit.
6. Benchmark runner, evaluation persistence and telemetry.
7. Connect all dashboard sections to API functionality and label unavailable features.
8. Add exhaustive tests; finish requested architecture/security/interview/portfolio docs and final audit reports.
9. Host commands: `python -m ruff check .`; `python -m pytest -v`; run `scripts/setup.ps1`, `scripts/verify.ps1`, and app startup scripts from project root.
