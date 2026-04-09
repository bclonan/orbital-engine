$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"

Set-Location "$PSScriptRoot\.."

Write-Host "Running API tests..."
uv run --no-sync --project apps/api pytest tests

Write-Host "Running web typecheck..."
npm run typecheck:web

Write-Host "Running web production build..."
npm run build:web

Write-Host "All checks passed."
