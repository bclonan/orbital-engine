 $env:UV_LINK_MODE = "copy"
Write-Host "Starting Orbit-AI API on http://127.0.0.1:8000"
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", "`$env:UV_LINK_MODE='copy'; `$env:PYTHONPATH='apps/api/src;packages/contracts/src;packages/orbit-engine/src;packages/ai-core/src'; Set-Location '$PSScriptRoot\..'; uv run --no-sync --project apps/api uvicorn --app-dir apps/api/src orbit_api.main:app --reload"
Write-Host "Starting Orbit-AI web app on http://127.0.0.1:5173"
npm run dev:web
