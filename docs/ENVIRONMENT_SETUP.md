# Environment setup

Prerequisites: Windows, Python 3.12, Git, and PowerShell. Docker is optional for Phase 1.

Create a fresh local environment from an accessible Python installation:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

The currently supplied `.venv` launcher exists but references a base interpreter path unavailable inside this environment. Recreating the venv with `py -3.12` from a terminal where Python is accessible repairs it. Then copy `.env.example` to `.env`, run Uvicorn and Streamlit as shown in README, and execute pytest/Ruff.

The approved `.venv` is ignored by Git. Do not place credentials in source control.
