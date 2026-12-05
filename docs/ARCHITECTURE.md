# Architecture

Phase 1 has a small API, dashboard, configuration, persistence, and observability foundation. `app.core.config` owns environment settings, `app.database` owns SQLAlchemy setup, `app.main` owns HTTP concerns, and `frontend/app.py` consumes the system information endpoint. Future capabilities remain separated into the planned package directories.

```mermaid
flowchart TB
  Browser --> Streamlit
  Streamlit --> FastAPI
  FastAPI --> Settings[Pydantic Settings]
  FastAPI --> DB[SQLAlchemy / SQLite]
  FastAPI --> Logs[Structured JSON logging]
```

SQLite is selected for the local, free demonstration. External tracing and generated test execution default off. The dashboard reports live backend status and clearly labels future modules as not implemented.
