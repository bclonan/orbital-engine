# Foundational Change Log

This log tracks structural changes to the project foundation as the spec evolves. It is intentionally focused on architecture, contracts, and scope-shaping changes instead of every small implementation edit.

## 2026-04-08 - Initial foundation

- Added a monorepo split across `apps/api`, `apps/web`, and shared Python packages.
- Added adapter-driven runtime boundaries so storage can evolve from JSON to database-backed implementations.
- Added a Vue 3 operator app for overview, datasets, orbits, rows, retrieval, and benchmarks.
- Added deterministic orbit extraction and modular reconstruction over `F19`.
- Added seeded synthetic reference data because the raw source matrix was not provided.
- Removed nothing.
- Why: establish a clean proof-oriented baseline with replayable extraction and a project-facing UI.

## 2026-04-08 - v2 benchmark-first upgrade

- Altered shared contracts to support confidence-aware extraction, multi-baseline retrieval channels, planner scoring, and promotion records.
- Added planner-state scoring and `POST /planner/score`.
- Added promotion governance records and `GET/POST /promotions`.
- Altered benchmark reporting to center OrbitBench-style metrics: replay exactness, compression ratio, token reduction, hybrid retrieval win rate, anomaly detection F1, planner-state accuracy, and latency budget ratio.
- Altered retrieval from a fixed vector-vs-hybrid comparison to a multi-baseline comparison across `vector`, `graph`, `memory`, and `hybrid`.
- Added promotion and planner pages to the Vue application.
- Added planner tasks and richer dataset metadata to the seed data.
- Removed no existing public endpoints.
- Why: align the implementation with the v2 spec's benchmark-first positioning, hybrid memory framing, and governance requirements without introducing hidden side systems.

## 2026-04-08 - Operator scripts and architecture runbook

- Added bootstrap, run, seed, verify, and smoke-test PowerShell scripts under `scripts/`.
- Added top-level npm aliases for those scripts.
- Added a dedicated architecture runbook in `docs/architecture.md`.
- Altered `README.md` from a short setup note into a fuller operator guide with run instructions and workflow documentation.
- Removed nothing.
- Why: make the project easier to run, validate, and understand without requiring users to infer the operating model from the codebase.

## 2026-04-08 - Expert usage guide

- Added `docs/expert-guide.md`.
- Altered `README.md` to link directly to the expert guide.
- Removed nothing.
- Why: provide a high-signal explanation of what the system is actually doing, how it fits into AI workflows, and how an expert should extend or operationalize it.

## 2026-04-08 - Model integration and training benchmark plan

- Added `docs/model-integration-plan.md`.
- Added `benchmarks/experiment-matrix.yaml`.
- Altered `README.md` to link to the model integration plan.
- Removed nothing.
- Why: define a concrete path to test Orbit-AI with sidecar inference, adapter tuning, supervised fine-tuning, and benchmark-driven validation before making stronger claims.

## 2026-04-08 - Training export and validation-pack integration

- Added `packages/ai-core/src/orbit_ai/training_export.py`.
- Added `scripts/export-training-data.ps1` and the `npm run export:training` entrypoint.
- Added `tests/test_training_export.py`.
- Added `docs/validation-program.md` and `benchmarks/validation-gates.yaml`.
- Altered `README.md` and `docs/model-integration-plan.md` to point to the exporter and validation program.
- Removed nothing.
- Why: turn the model-integration plan and the validation pack into executable repo capabilities with training-data export paths and explicit success/kill gates.

## 2026-04-08 - Real trace eval path and validation runner

- Added semi-real datasets `data/seed/real-agent-traces.json` and `data/seed/workflow-remediation-traces.json`.
- Added `packages/ai-core/src/orbit_ai/evaluation.py`.
- Added `scripts/run-evals.ps1` and the `npm run evals` entrypoint.
- Added `benchmarks/train_configs/` starter configs for sidecar, adapter, and SFT workflows.
- Added `tests/test_evaluation.py`.
- Altered `README.md`, `docs/model-integration-plan.md`, and `docs/validation-program.md` to document the new eval path.
- Removed nothing.
- Why: complete the next practical step after the training exporter by making the repo capable of running proxy mode evaluations and checking them against the validation gates on more realistic trace data.

## 2026-04-08 - Prove-or-kill pipeline command

- Added `scripts/prove-or-kill.ps1`.
- Added the `npm run prove` entrypoint.
- Altered `README.md` to expose the command.
- Removed nothing.
- Why: make the full validation workflow easy to rerun consistently from one command.

## 2026-04-08 - Markets execution and validation blueprint implementation

- Added `data/seed/market-regime-traces.json`.
- Extended shared contracts with market execution, signal, backtest, risk, and connector models.
- Added market-facing runtime services and API routes for ingest, feature backfill, memory extraction, signals, backtests, portfolio risk, and markets overview.
- Added Vue operator views for markets workbench, backtests, and risk.
- Added `docs/markets-execution-blueprint.md`, `docs/markets-backlog-workbook.md`, and `docs/markets-benchmark-harness-plan.md`.
- Altered `README.md` and `docs/validation-program.md` to include the markets profile.
- Removed nothing.
- Why: complete the attached markets execution and validation blueprints in repo-native form with runnable APIs, seeded data, operator surfaces, and blueprint documentation.

## 2026-04-08 - Attached markets runtime demo integration

- Added `data/demo/demo_market_dataset.json`, `data/demo/market_prices.csv`, `data/demo/demo_pipeline_output.txt`, and `data/demo/demo_benchmark_summary.json`.
- Added reusable market-series orbitization and demo benchmark modules in `packages/orbit-engine/src/orbit_engine/market.py`, `packages/ai-core/src/orbit_ai/market_benchmarks.py`, and `packages/ai-core/src/orbit_ai/market_demo.py`.
- Extended shared contracts with direct sequence extraction, price-series orbitization, and demo backtest response models.
- Added `POST /markets/orbitize` and `POST /markets/backtest`.
- Added `scripts/run_demo_market_pipeline.py`, `scripts/run_market_demo_benchmark.py`, and the `npm run demo:market` and `npm run bench:market-demo` entrypoints.
- Added regression coverage in `tests/test_market_runtime.py` and expanded API coverage in `tests/test_api.py`.
- Added `docs/markets-demo-runtime.md` and updated `README.md`.
- Removed nothing.
- Why: integrate the attached runtime zip and demo artifacts as a reproducible, adapter-friendly demo path without replacing the broader platform architecture already in place.

## 2026-04-09 - Provider-agnostic plugin rack and operator terminal

- Added a repo-level `plugins/` directory with discoverable market-data and execution adapters.
- Added dynamic plugin loading in `apps/api/src/orbit_api/plugins/`.
- Added market-data plugins for `demo-market-data`, `coinbase-public`, and `alpha-vantage`.
- Added a local `paper-broker` execution plugin with durable portfolio and blotter state.
- Extended shared contracts with plugin, terminal, and paper-trading models.
- Added live operator endpoints for plugin discovery, terminal snapshots, live market condensation, paper portfolio inspection, and paper order submission.
- Added a new terminal-grade Vue page and a plugin rack page.
- Altered the operator scripts to use `uv run --no-sync` after bootstrap and set `UV_LINK_MODE=copy` for better Windows/OneDrive resilience.
- Removed nothing.
- Why: turn the project into a genuinely usable operator tool with real feed adapters, a safe execution rehearsal path, and a UI that uses the orbit substrate as a working application surface instead of only a research scaffold.
