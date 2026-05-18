$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"
$env:PYTHONPATH = "apps/api/src;packages/contracts/src;packages/orbit-engine/src;packages/ai-core/src"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

uv run --no-sync --project apps/api python scripts/run_demo_market_pipeline.py
