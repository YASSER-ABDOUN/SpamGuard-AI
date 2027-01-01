$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path frontend\dist\index.html)) { throw 'Run setup.ps1 first.' }
Write-Output 'SpamGuard AI  http://127.0.0.1:8000  |  Ctrl+C to stop'
& .\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
exit $LASTEXITCODE
