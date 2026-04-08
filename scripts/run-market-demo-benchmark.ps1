$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

uv run --project apps/api python scripts/run_market_demo_benchmark.py
