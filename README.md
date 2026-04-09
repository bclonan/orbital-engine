# Orbit-AI Engine

Orbit-AI Engine is a hybrid external-memory platform for repeated dynamics. It compiles recurring traces into canonical orbit objects, keeps exact replay contracts when available, compares multiple retrieval baseline families, scores likely next states for planning, and exposes the whole system through a Vue operator app and FastAPI runtime.

The included seed dataset is synthetic and derived from the supplied specs and diagrams because the original raw reference matrix was not bundled with the request. The runtime is generic and can ingest replacement datasets through the API or local seed flow.

## What This Project Does

- Extracts canonical orbit families from repeating sequences.
- Stores compact `RowSpec` objects instead of relying only on raw history.
- Builds exact modular replay contracts over `F19`.
- Compares retrieval baselines across `vector`, `graph`, `memory`, and `hybrid`.
- Scores next likely states and sink risk for stateful planning.
- Tracks benchmark evidence and promotion records.
- Keeps a foundational change log as the architecture evolves.

## Stack

- FastAPI for the runtime and API layer.
- Vue 3 + Vite for the operator-facing web app.
- Shared Pydantic contracts for transport-neutral schemas.
- Deterministic orbit and modular reconstruction packages.
- JSON-backed adapters for local persistence.
- Notebooks, tests, and run scripts for development and validation.

## Repository Layout

- `apps/api`
  FastAPI app, runtime orchestration, HTTP routes, and storage adapters.
- `apps/web`
  Vue app for overview, terminal operations, plugins, datasets, orbits, rows, planner, retrieval, benchmarks, and governance.
- `packages/contracts`
  Shared data contracts.
- `packages/orbit-engine`
  Orbit extraction and exact reconstruction logic.
- `packages/ai-core`
  Retrieval, anomaly, planner, and benchmark logic.
- `data/seed`
  Seed datasets.
- `data/artifacts`
  Generated runtime artifacts and promotion records.
- `docs/architecture.md`
  Architecture walkthrough.
- `docs/foundational-change-log.md`
  Structural changes and why they happened.
- `notebooks`
  Exploration and validation notebooks.
- `scripts`
  Bootstrap, seed, run, smoke, and verify scripts.
- `plugins`
  Provider-agnostic market-data and execution adapters loaded at runtime.

## Quick Start

### 1. Bootstrap the workspace

```powershell
npm run bootstrap
```

This does two things:

- syncs the Python workspace with `uv`
- installs the web dependencies with `npm`

### 2. Seed the local runtime data

```powershell
npm run seed
```

This imports every JSON dataset under `data/seed`, runs extraction, rebuilds benchmark artifacts, and refreshes the local runtime snapshots.

### 3. Start the API

```powershell
npm run run:api
```

The API will be available at [http://127.0.0.1:8000](http://127.0.0.1:8000).

### 4. Start the web app

In a second terminal:

```powershell
npm run run:web
```

The web app will be available at [http://127.0.0.1:5173](http://127.0.0.1:5173).

### 5. Optional one-command local dev

```powershell
npm run dev
```

This starts the API in a separate PowerShell process and then starts the web app.

### 6. Open the practical terminal

After the API and web app are running, open the `Terminal` page in the UI.

That page is the practical operator surface for:

- live market-data plugins
- orbit-state compression of real candles
- plugin health
- paper order entry
- portfolio and blotter tracking

## Run Scripts

- `npm run bootstrap`
  Install Python and web dependencies.
- `npm run seed`
  Import local seed datasets and rebuild runtime artifacts.
- `npm run demo:market`
  Reproduce the attached demo pipeline output for raw sequence extraction and price-series orbitization.
- `npm run bench:market-demo`
  Reproduce the attached demo benchmark summary for the demo market dataset.
- `npm run export:training`
  Export JSONL bundles for next-state prediction, retrieval reranking, and anomaly classification.
- `npm run evals`
  Run proxy evaluations for `raw`, `sidecar`, `adapter`, and `sft` modes against the validation gates.
- `npm run prove`
  Run the full prove-or-kill pipeline: seed, export training bundles, generate eval reports, and verify the repo.
- `npm run run:api`
  Start the FastAPI runtime with reload.
- `npm run run:web`
  Start the Vue app with Vite.
- `npm run smoke:api`
  Hit `/health` and `/overview` on a running API.
- `npm run verify`
  Run backend tests, frontend typecheck, and frontend production build.
- `npm run dev`
  Start API and web together for local development.

## Test And Verification

Run the full verification suite:

```powershell
npm run verify
```

That script runs:

- `uv run --project apps/api pytest tests`
- `npm run typecheck:web`
- `npm run build:web`

If you want just the API smoke check while the server is already running:

```powershell
npm run smoke:api
```

## How To Use The App

### Overview

Start on the Overview page to see:

- dataset summary
- orbit family counts
- replay and compression metrics
- recent run receipts
- latest promotion records

### Terminal

Use the Terminal page when you want the system to behave like a practical tool rather than a static benchmark shell.

It lets you:

- choose a market-data plugin such as `coinbase-public`, `alpha-vantage`, or `demo-market-data`
- condense live candles into orbit states and compact cycle memory
- inspect signal, phase, anomaly pressure, and compression ratio per symbol
- place paper orders through the built-in `paper-broker`
- monitor portfolio, blotter, and plugin health in one place

### Plugins

Use the Plugins page to inspect:

- installed adapters under `plugins/`
- auth requirements
- default symbols
- capabilities
- live health status

### Datasets

Use the Datasets page to inspect the seeded dataset and each row spec:

- prefix path
- terminal orbit
- phase
- confidence
- anomaly score

### Orbits

Use the Orbits page to inspect canonical terminal components:

- orbit ID
- period
- member rows
- feeder counts
- confidence

### Row Inspector

Open a row to see:

- the raw sequence
- the prefix
- the terminal cycle
- convergence length
- confidence
- anomaly reason

### Planner

Use the Planner page to:

- select a row
- score likely next states
- inspect sink risk
- see reasoning for the branch suggestions

### Retrieval Lab

Use the Retrieval Lab to compare:

- `vector`
- `graph`
- `memory`
- `hybrid`

Each channel shows hits, scores, notes, and latency so you can compare retrieval families side by side.

### Benchmarks

Use the Benchmark Center to review:

- replay exactness
- compression ratio
- token reduction
- hybrid retrieval win rate
- anomaly detection F1
- planner-state accuracy
- latency budget ratio

You also get per-baseline scorecards for the current dataset snapshot.

### Governance

Use the Governance page to:

- promote a dataset-wide configuration or a specific orbit family
- add an approval note
- inspect rollback targets
- review prior promotions

## API Endpoints

- `GET /health`
- `GET /overview`
- `GET /markets/overview`
- `POST /markets/orbitize`
- `POST /markets/backtest`
- `POST /markets/live`
- `GET /plugins`
- `GET /plugins/health`
- `POST /terminal/overview`
- `GET /paper/portfolio`
- `POST /paper/orders`
- `POST /paper/reset`
- `GET /datasets`
- `GET /datasets/{dataset_id}`
- `POST /datasets/import`
- `POST /runs/extract`
- `GET /orbits`
- `GET /rows/{id}`
- `POST /retrieval/query`
- `POST /planner/score`
- `POST /benchmarks/run`
- `GET /promotions`
- `POST /promotions`
- `GET /runs/{artifact}/artifacts`

## Seeding New Data

The current local seed flow uses JSON files under `data/seed`.

Each dataset should follow the shared contract shape:

- `dataset`
- `rows`
- optional `retrieval_tasks`
- optional `anomaly_rows`
- optional `planner_tasks`

After adding a new JSON file there, run:

```powershell
npm run seed
```

If you want training-ready exports for evaluation or model work, run:

```powershell
npm run export:training
```

That writes JSONL bundles and a manifest under `data/artifacts/training/<dataset-id>/`.

To generate evaluation reports from those exports, run:

```powershell
npm run evals
```

That writes reports under `data/artifacts/experiments/<dataset-id>/`.

If you want to import through HTTP instead, POST the same payload to `/datasets/import`.

## Architecture Summary

The project uses a clean hexagonal shape.

- `packages/contracts` is the shared schema layer.
- `packages/orbit-engine` is the deterministic math and extraction core.
- `packages/ai-core` is the benchmark and AI-side scoring layer.
- `apps/api` is the orchestration shell with adapter ports and HTTP routes.
- `apps/web` is the operator UI and does not reimplement backend logic.

Read the full architecture walkthrough here:

[Architecture](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/architecture.md)

If you want the expert-level explanation of what the system is for, how it works, how to extend it, and how to use it in AI workflows, read:

[Expert Guide](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/expert-guide.md)

If you want the concrete plan for integrating this with model training, sidecar inference, and benchmark-based validation, read:

[Model Integration Plan](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/model-integration-plan.md)

If you want the repo-specific falsifiable benchmark gates derived from the validation pack, read:

[Validation Program](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/validation-program.md)

For the markets-specific execution, backlog, and benchmark blueprints, read:

- [Markets Execution Blueprint](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/markets-execution-blueprint.md)
- [Markets Backlog Workbook](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/markets-backlog-workbook.md)
- [Markets Benchmark Harness Plan](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/markets-benchmark-harness-plan.md)

## Operational Notes

- Local persistence is JSON-backed by design so development stays simple.
- The adapters are shaped so Postgres, Redis, object storage, and stronger retrieval backends can replace the current local implementations later.
- Live market-data and execution providers are now loaded from the repo-level `plugins/` directory instead of being hard-coded into the runtime.
- The built-in execution path is paper-only by default and is intentionally separated from market-data plugins.
- The current `vector`, `graph`, and `memory` baselines are local proxy baselines intended for clean scaffolding, not final production-strength benchmark claims.
- The included benchmark suite is a strong starting point, but broader claims should wait until real agent or workflow traces are added.
- Semi-real datasets now exist for `real-agent-traces` and `workflow-remediation-traces` to exercise the integration and validation paths locally.
- A markets profile dataset now exists at `market-regime-traces` and drives the new markets workbench, signal, backtest, and risk surfaces.
- A demo runtime profile now exists under `data/demo` and reproduces the attached market runtime benchmark and pipeline outputs for regression testing.

## Change Tracking

Foundational architectural changes are recorded here:

[Foundational Change Log](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/foundational-change-log.md)

For the attached runtime-zip-compatible demo flow, read:

[Markets Demo Runtime](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/markets-demo-runtime.md)

For the real-feed plugin system and the practical terminal workflow, read:

[Live Plugins And Terminal](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/live-plugins-and-terminal.md)
