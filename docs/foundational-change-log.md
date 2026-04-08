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
