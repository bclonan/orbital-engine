# Markets Demo Runtime

This document explains the demo-oriented runtime path integrated from the attached `orbit-ai-markets-runtime-v1.zip` bundle and the paired demo artifacts.

## What Was Integrated

- A deterministic price-to-state adapter that converts float price series into discrete orbit states.
- A reusable orbit extraction helper for recurring state windows with anomaly scoring.
- Direct market-series APIs for orbitization and benchmark backtesting:
  - `POST /markets/orbitize`
  - `POST /markets/backtest`
- A small reproducible demo dataset under `data/demo/`.
- Scripts that regenerate the attached demo outputs:
  - `npm run demo:market`
  - `npm run bench:market-demo`

## Why It Lives Alongside The Main Markets Profile

The existing `market-regime-traces` dataset and markets workbench model the platform-oriented runtime: ingestion, feature backfill, memory extraction, scoring, risk, and benchmark governance.

The demo runtime serves a different purpose:

- it gives us a raw price-series path that is easy to test
- it preserves compatibility with the attached runtime bundle
- it creates a compact proving ground for baseline comparisons
- it provides a stable golden fixture for future refactors

## How It Works

1. Prices are converted to percentage returns.
2. Returns are bucketized into discrete state symbols using configurable band edges.
3. The state stream is scanned for the strongest repeating cycle.
4. The orbit replay path forecasts the next discrete state.
5. The benchmark runner compares four deterministic baselines:
   - `last_state`
   - `majority_window`
   - `motif_knn`
   - `orbit`

## Demo Files

- `data/demo/demo_market_dataset.json`
- `data/demo/market_prices.csv`
- `data/demo/demo_pipeline_output.txt`
- `data/demo/demo_benchmark_summary.json`

## Expected Outputs

`npm run demo:market` regenerates:

- `data/artifacts/demo/demo_pipeline_output.txt`

`npm run bench:market-demo` regenerates:

- `data/artifacts/demo/demo_benchmark_summary.json`

Those outputs are intentionally checked by tests so this demo path remains reproducible as the codebase evolves.
