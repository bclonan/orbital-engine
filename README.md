# Orbit-AI Engine

Orbit-AI Engine is a clean-room implementation of the provided project spec: a compact orbit-native runtime that converts repeating sequence or matrix structure into canonical orbit classes, exact modular reconstruction contracts, hybrid retrieval, anomaly scoring, and an operator-facing Vue app.

The seed dataset included here is a synthetic reference built from the supplied diagrams because the original raw matrix was not bundled with the request. The engine itself is generic and can ingest replacement datasets through the API.

## Stack

- FastAPI for the runtime and API layer.
- Vue 3 + Vite for the project-facing operator UI.
- Shared Python contracts for adapter-agnostic data exchange.
- Exact reconstruction over `F19` using modular row factorization.
- Notebooks and tests for validation and exploration.

## Repository Layout

- `apps/api`: FastAPI runtime, ports, and filesystem adapters.
- `apps/web`: Vue 3 frontend with dashboards for datasets, orbits, rows, retrieval, and benchmarks.
- `packages/contracts`: shared Pydantic contracts.
- `packages/orbit-engine`: deterministic extraction and reconstruction logic.
- `packages/ai-core`: retrieval, anomaly, and benchmark utilities.
- `data/seed`: seeded datasets and benchmark scenarios.
- `notebooks`: exploratory notebooks for orbit extraction and reconstruction.
- `docs/adr`: lightweight architecture decisions.

## Quick Start

### API

```powershell
uv sync --project apps/api --extra dev
uv run --project apps/api uvicorn orbit_api.main:app --reload
```

The API starts on `http://127.0.0.1:8000`.

### Web

```powershell
npm install
npm run dev:web
```

The web app starts on `http://127.0.0.1:5173`.

### One-command local dev

```powershell
npm run dev
```

## Key Endpoints

- `GET /overview`
- `GET /datasets`
- `POST /runs/extract`
- `GET /orbits`
- `GET /rows/{id}`
- `POST /retrieval/query`
- `POST /benchmarks/run`
- `GET /runs/{artifact}/artifacts`

## Validation

```powershell
uv run --project apps/api pytest tests
npm run build:web
```

## Notes

- The included benchmark suite measures compression ratio, reconstruction accuracy, hybrid retrieval lift, and anomaly detection rate.
- Storage is intentionally adapter-friendly. The current implementation uses JSON-backed repositories, but the ports are shaped for a database-backed upgrade path.
