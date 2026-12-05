$ErrorActionPreference = 'Continue'
Set-Location (Split-Path -Parent $PSScriptRoot)
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Project virtual environment is missing. Run scripts/setup.ps1.' }
& $python -m ruff check .; $ruff = $LASTEXITCODE
& $python -m pytest -v; $tests = $LASTEXITCODE
Write-Output "Ruff exit code: $ruff"
Write-Output "Pytest exit code: $tests"
if ($ruff -ne 0 -or $tests -ne 0) { exit 1 }
