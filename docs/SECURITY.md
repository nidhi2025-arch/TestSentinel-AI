# Security boundaries

- Synthetic data only. Never upload or commit real banking, customer, payment, credential, or secret data.
- `.env`, local databases, logs, and local FAISS indexes are excluded from Git.
- API keys use Pydantic `SecretStr` and are never returned by system-info routes.
- Structured logs redact common API-key, password, authorization, token, and secret patterns.
- Unexpected API errors return generic client messages; details remain in redacted server logs.
- Generated code is represented only as a structured JSON artifact and is never imported or executed.
- Execution policy is fail-closed and remains disabled until an isolated runner is independently verified.
- Approval signatures bind artifact hash, operation, expiry, and nonce. Approval creation requires a matching `X-Reviewer-ID`; consumption is single-use and audited.
- MCP exposes one read-only knowledge search tool. It requires caller identity and the configured shared secret, and records audit events.
- Upload ingestion is limited to UTF-8 TXT, Markdown, or JSON and 1 MB per document.
- Production settings reject default approval and MCP secrets and reject debug mode.
- Reviewer identity is a controlled-demo header, not production IAM. Add an external identity provider before production use.
- SQLite and local in-memory synthetic banking state are appropriate for a portfolio demo, not multi-user production scale.
