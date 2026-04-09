 $env:UV_LINK_MODE = "copy"
Write-Host "Starting Orbit-AI API on http://127.0.0.1:8000"
Start-Process powershell -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", "`$env:UV_LINK_MODE='copy'; Set-Location '$PSScriptRoot\..'; uv run --no-sync --project apps/api uvicorn orbit_api.main:app --reload"
Write-Host "Starting Orbit-AI web app on http://127.0.0.1:5173"
npm run dev:web
