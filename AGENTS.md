# TestSentinel AI contributor instructions

## Architecture rules
- Keep API, agents, providers, persistence, security, execution, and UI responsibilities modular.
- Validate external and model-produced data with typed schemas.
- Keep model providers optional; local mock mode is the default.
- Keep database access behind `app.database` services.

## Coding standards
- Use Python 3.11+ type hints, clear names, small modules, and Ruff formatting/lint rules.
- Add tests for behavior changes and keep configuration centralized.
- Do not log secrets, credentials, personal information, or raw sensitive payloads.

## Security requirements
- Use synthetic data only. Treat uploads and generated code as untrusted.
- Never execute generated code directly on the host. Require explicit approval and isolation.
- Keep test execution and external tracing disabled by default.
- Never commit credentials or actual `.env` files.

## Phase instructions
- Implement only the currently approved phase and stop at its acceptance gate.
- Do not begin a later phase without explicit user approval.
- Do not fabricate metrics, evaluation outcomes, or completed functionality.
- Work only inside this repository; never modify unrelated projects.
- Update `docs/PROGRESS.md` with actual decisions, checks, and blockers.

## Testing
- Run relevant Pytest and Ruff checks for implementation changes.
- Report exact executed commands and results. Never represent skipped or unrun checks as passing.
