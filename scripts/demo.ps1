$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$body = @{ requirement = 'A transfer requires active accounts, sufficient funds and an idempotency key.' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/v1/analysis' -ContentType 'application/json' -Body $body
