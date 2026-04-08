# ADR 0001: Adapter-Driven Orbit Runtime

## Status
Accepted

## Decision
The project uses a hexagonal layout:

- `packages/contracts` holds transport-neutral contracts.
- `packages/orbit-engine` owns deterministic extraction and reconstruction logic.
- `packages/ai-core` layers retrieval, anomaly scoring, and benchmark logic on top of orbit facts.
- `apps/api` depends on ports, then binds filesystem adapters at runtime.
- `apps/web` consumes the API and stays agnostic to backend storage details.

## Why
The source spec calls for a reusable orbit extraction engine and an operator-facing product. Keeping the runtime behind ports makes it easy to swap filesystem storage for Postgres, Redis, or object storage later without rewriting the orbit logic.

## Consequences
- Domain logic remains testable without FastAPI.
- The storage layer is replaceable.
- Vue pages can evolve independently from extraction internals.

