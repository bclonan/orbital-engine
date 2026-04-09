$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"

Set-Location "$PSScriptRoot\.."
uv run --no-sync --project apps/api uvicorn orbit_api.main:app --reload
