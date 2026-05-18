$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"
$env:PYTHONPATH = "apps/api/src;packages/contracts/src;packages/orbit-engine/src;packages/ai-core/src"

Set-Location "$PSScriptRoot\.."
uv run --no-sync --project apps/api uvicorn --app-dir apps/api/src orbit_api.main:app --reload
