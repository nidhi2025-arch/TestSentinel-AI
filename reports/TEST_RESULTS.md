# Test results

## Verified in this session

- Ruff: passed with `50 files left unchanged` and `All checks passed!`.
- Python compileall: passed for `app`, `frontend`, and `tests` using the Codex runtime Python 3.12.14.
- Secret scan: no credential or token pattern found; provider key references are configuration code or tests for redaction.
- Git hygiene: virtual environments, `.env`, SQLite databases, caches, logs, and local RAG indexes are ignored.

## Not verified

- Pytest and runtime import/startup checks were not completed because the Windows project venv points to a missing Python installation, the available Anaconda environment lacks project dependencies, and installing a temporary environment failed with `No space left on device`.
- Docker build/compose was not verified because Docker availability was not established.

No unrun test is represented as passing.
