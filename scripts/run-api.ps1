$ErrorActionPreference = "Stop"

Set-Location "$PSScriptRoot\.."
uv run --project apps/api uvicorn orbit_api.main:app --reload

