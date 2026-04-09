$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

uv run --no-sync --project apps/api python scripts/run_market_demo_benchmark.py
