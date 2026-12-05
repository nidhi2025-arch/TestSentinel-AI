$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Run scripts/setup.ps1 first.' }
Start-Process -FilePath $python -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000' -WindowStyle Hidden
Start-Process -FilePath $python -ArgumentList '-m','streamlit','run','frontend/app.py','--server.port','8501' -WindowStyle Hidden
Write-Output 'API http://127.0.0.1:8000/docs | Dashboard http://localhost:8501'
