# Deployment

TestSentinel AI is a two-process application: FastAPI serves the API and Streamlit serves the dashboard. Both need access to the same persistent SQLite database and `RAG_INDEX_DIR`. Use Synthetic Data only.

## Local

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -e ".[dev]"
.\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

In another terminal:

```powershell
.\\.venv\\Scripts\\python.exe -m streamlit run frontend/app.py --server.address 0.0.0.0 --server.port 8501
```

## Docker Compose

```powershell
docker compose up --build
```

Compose uses a non-root image, a persistent data volume, read-only containers, dropped Linux capabilities, and keeps generated execution disabled.

## Free public deployment

Use a host that supports two services and persistent storage, such as Render or a comparable free container host. Create one web service for the API and one for Streamlit. The host creates the public URLs after account authorization; no live URL is stored in this repository.

API start command:

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Dashboard start command:

```text
streamlit run frontend/app.py --server.address 0.0.0.0 --server.port $PORT
```

Set dashboard `API_BASE_URL` to the API service public URL. Configure persistent storage for `DATABASE_URL` and `RAG_INDEX_DIR`; ephemeral free containers lose runs and uploaded chunks on restart.

Required controls:

- `APP_ENV=production`
- strong random `APPROVAL_SECRET`
- strong random `MCP_SHARED_SECRET`
- `ENABLE_TEST_EXECUTION=false`
- `ENABLE_EXTERNAL_TRACING=false` unless explicitly reviewed
- `LLM_PROVIDER=mock` unless an approved provider secret is configured

Do not deploy with real banking, customer, payment, credential, or secret data. Generated-code execution remains disabled because no isolated runner is included or verified.
