$ErrorActionPreference = "Stop"

Set-Location "$PSScriptRoot\.."

Write-Host "Running API tests..."
uv run --project apps/api pytest tests

Write-Host "Running web typecheck..."
npm run typecheck:web

Write-Host "Running web production build..."
npm run build:web

Write-Host "All checks passed."

