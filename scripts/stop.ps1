$ErrorActionPreference = 'Continue'
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'uvicorn app.main:app|streamlit run frontend/app.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue }
Write-Output 'Stopped matching TestSentinel API/UI processes, if any.'
