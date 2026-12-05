$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { throw 'Python is not on PATH. Install/use Python 3.12 in your user environment.' }
if (-not (Test-Path '.venv\Scripts\python.exe')) { & $python.Source -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install -e '.[dev]'
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
Write-Output 'Setup complete. Optional AI dependencies: python -m pip install -e ".[dev,ai]"'
