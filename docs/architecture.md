# Architecture

## Purpose

Orbit-AI Engine is a hybrid external-memory platform for repeated dynamics. It compiles recurring traces into canonical orbit objects, keeps replayable reconstruction contracts, and exposes those structures to retrieval, anomaly, planning, and governance workflows.

## Design Principles

- Keep domain logic outside the transport layer.
- Keep storage replaceable through adapter ports.
- Keep benchmark evidence close to runtime outputs.
- Keep operator workflows inspectable and auditable.
- Keep the online path narrow by precomputing orbit and reconstruction features.

## High-Level Layout

```mermaid
flowchart LR
    A["Seed / Imported Datasets"] --> B["Orbit Runtime"]
    B --> C["Orbit Extraction"]
    B --> D["Reconstruction Contracts"]
    B --> E["AI Core"]
    E --> F["Retrieval Channels"]
    E --> G["Planner-State Scoring"]
    E --> H["Benchmark Harness"]
    B --> I["Promotion Records / Receipts"]
    F --> J["FastAPI API"]
    G --> J
    H --> J
    I --> J
    J --> K["Vue Operator App"]
```

## Monorepo Structure

- `apps/api`
  FastAPI application, HTTP routes, runtime orchestration, and filesystem adapters.
- `apps/web`
  Vue 3 operator app for overview, datasets, orbits, planner scoring, retrieval comparison, benchmarks, and governance.
- `packages/contracts`
  Shared Pydantic contracts that define runtime payloads and API shapes.
- `packages/orbit-engine`
  Deterministic orbit extraction and modular reconstruction logic.
- `packages/ai-core`
  Retrieval baselines, anomaly scoring, planner-state scoring, and OrbitBench-style reports.
- `data/seed`
  Seed datasets and benchmark fixtures.
- `docs`
  Architecture decisions, change log, and operating docs.

## Backend Architecture

### `packages/contracts`

This package is the canonical schema layer. It contains:

- Dataset metadata and rows
- Orbit classes and row specs
- Reconstruction contracts
- Retrieval comparisons and baseline channel results
- Planner score requests and responses
- Benchmark reports and scorecards
- Promotion records and runtime receipts

Every backend package depends on these contracts so the system evolves from one shared language.

### `packages/orbit-engine`

This is the deterministic core.

- `extractor.py`
  Finds prefixes, terminal cycles, sinks, phase offsets, and confidence values.
- `modmath.py`
  Performs modular algebra over `F19`.
- `reconstruction.py`
  Builds exact replay contracts from basis rows and coefficients.

This layer is intentionally transport-agnostic and does not know about FastAPI or file storage.

### `packages/ai-core`

This layer sits on top of the orbit facts.

- `retrieval.py`
  Produces side-by-side retrieval channels for `vector`, `graph`, `memory`, and `hybrid`.
- `anomalies.py`
  Scores delayed convergence, sink entry, and family deviation.
- `planner.py`
  Predicts likely next states and sink risk from orbit position.
- `benchmarks.py`
  Produces OrbitBench-style metrics and baseline scorecards.

### `apps/api`

This is the orchestration shell.

- `domain/ports.py`
  Defines interfaces for datasets, artifacts, and promotions.
- `adapters/filesystem.py`
  Current JSON-backed adapters for repository and artifact persistence.
- `application/runtime.py`
  Wires the ports and core packages together.
- `api/routes.py`
  Exposes the runtime through HTTP endpoints.

This is hexagonal architecture in practice: domain and runtime logic do not depend on the concrete storage implementation.

## Frontend Architecture

The Vue app is intentionally thin.

- `services/api.ts`
  Typed HTTP client for all runtime endpoints.
- `router/index.ts`
  Route map for operator workflows.
- `views/*`
  Task-focused pages:
  - Overview
  - Datasets
  - Orbits
  - Row inspector
  - Planner
  - Retrieval lab
  - Benchmarks
  - Governance

The frontend does not reimplement orbit logic. It renders runtime artifacts produced by the API.

## Data Flow

### Seeding / Import

1. A dataset JSON file is loaded.
2. The runtime stores it through the dataset repository.
3. Orbit extraction generates canonical orbit classes and row specs.
4. Reconstruction contracts are generated.
5. Benchmark reports are generated.
6. Receipts and artifacts are written to `data/artifacts`.

### Retrieval

1. A query is submitted.
2. The runtime loads the current snapshot.
3. AI core scores every row through baseline families.
4. The API returns channel-by-channel results and records a receipt.

### Planning

1. A row or ad hoc sequence is selected.
2. The runtime resolves its row spec.
3. Planner scoring predicts likely next states and sink risk.
4. The UI displays candidates and reasoning.

### Promotion

1. An operator approves a dataset or orbit family.
2. A promotion record is created with a rollback pointer.
3. A receipt is written for auditability.

## Current Persistence Model

- Dataset repository: JSON files in `data/seed`
- Artifacts: JSON files in `data/artifacts`
- Promotions: JSON ledger in `data/artifacts/promotions.json`

This is intentionally simple for local development. The ports are shaped so Postgres, Redis, and object storage can replace these adapters later without changing orbit logic.

## Current Benchmark Model

The current implementation supports local proxy baselines and OrbitBench-style metrics:

- Replay exactness
- Compression ratio
- Token reduction
- Hybrid retrieval win rate
- Anomaly detection F1
- Planner-state accuracy
- Latency budget ratio

The spec calls for stronger external baselines over time. The current scaffold is the place to plug them in.

## Why This Shape

- It keeps the codebase clean by separating contracts, math, orchestration, and UI.
- It supports incremental upgrades from local prototype to production services.
- It gives every user-facing answer a runtime artifact and a path back to the underlying mechanism.
