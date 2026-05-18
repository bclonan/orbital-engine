# AGENTS.md

## Project Mission

Orbit-AI Engine is a production-oriented research and operator platform for extracting repeated sequence dynamics into compact orbit memory, replaying them deterministically, benchmarking retrieval/planning behavior, and exposing those workflows through a FastAPI runtime and Vue operator console.

The mission of this repository is not to ship a toy demo. Runtime behavior must be truthful, stateful where appropriate, and safe when configuration is missing.

## Current Architecture Summary

- `packages/contracts`
  Shared Pydantic contracts used by API, engine, AI core, and plugins.
- `packages/orbit-engine`
  Deterministic orbit extraction, modular reconstruction, and price-series orbitization.
- `packages/ai-core`
  Retrieval comparison, anomaly scoring, planner scoring, training export, evaluation, and market benchmark helpers.
- `apps/api`
  FastAPI shell, runtime orchestration, filesystem-backed adapters, and plugin loading.
- `apps/web`
  Vue 3 + Vite operator application for overview, terminal, markets, datasets, orbits, planner, retrieval, benchmarks, backtests, risk, and governance.
- `plugins`
  Runtime-loaded market-data and execution adapters.
- `data/seed`
  Seed datasets used for local development, evaluation, and benchmarking.
- `data/artifacts`
  Runtime receipts, plugin state, generated training bundles, evaluation reports, and derived artifacts.

## Tech Stack

- Python 3.12
- FastAPI
- Pydantic v2
- httpx
- uv / uvicorn / pytest
- Vue 3
- Vue Router
- TypeScript
- Vite
- PowerShell helper scripts
- Dockerfiles and `docker-compose.yml` for local containerized startup

## Repository Map

- `README.md`: user-facing overview and quick start
- `AGENTS.md`: authoritative repo guide for Codex and future agents
- `apps/api/src/orbit_api/main.py`: API app entrypoint
- `apps/api/src/orbit_api/api/routes.py`: HTTP routes
- `apps/api/src/orbit_api/application/runtime.py`: runtime orchestration
- `apps/api/src/orbit_api/adapters/filesystem.py`: JSON persistence adapters
- `apps/api/src/orbit_api/plugins/*`: plugin loader and base classes
- `apps/web/src/services/api.ts`: typed frontend API client
- `apps/web/src/router/index.ts`: route configuration
- `apps/web/src/views/*`: operator workflows
- `packages/contracts/src/orbit_contracts/models.py`: canonical domain models
- `packages/orbit-engine/src/orbit_engine/*`: deterministic extraction/reconstruction core
- `packages/ai-core/src/orbit_ai/*`: AI-side scoring, eval, and export helpers
- `tests/*`: backend and integration-style test suite
- `scripts/*`: bootstrap, run, seed, smoke, and verification commands
- `infra/docker/*`: container build definitions
- `docs/*`: architecture, audit, roadmap, requirements, and operational docs

## Setup Commands

From repo root:

```powershell
npm run bootstrap
```

Manual equivalent:

```powershell
uv sync --project apps/api --extra dev
npm install
```

## Development Commands

API:

```powershell
npm run run:api
```

Web:

```powershell
npm run run:web
```

Combined local dev:

```powershell
npm run dev
```

## Build Commands

Web production build:

```powershell
npm run build:web
```

Docker compose:

```powershell
docker compose up --build
```

## Test Commands

All repo verification:

```powershell
npm run verify
```

API tests only:

```powershell
npm run test:api
```

API smoke check against a running server:

```powershell
npm run smoke:api
```

## Lint / Typecheck Commands

Current repo gate:

```powershell
npm run typecheck:web
```

Notes:

- There is no dedicated Python linter configured yet.
- There is no dedicated frontend lint script configured yet.
- If you add either, update `README.md`, `AGENTS.md`, and the verification scripts in the same change.

## Database / Persistence Commands

There is no relational database in the current implementation.

Current persistence model:

- datasets: `data/seed/*.json`
- receipts and generated artifacts: `data/artifacts/*`
- promotion ledger: `data/artifacts/promotions.json`
- paper broker state: `data/artifacts/plugins/paper-broker/state.json`

Seed / rebuild local runtime artifacts:

```powershell
npm run seed
```

Training export:

```powershell
npm run export:training
```

Evaluation reports:

```powershell
npm run evals
```

## Environment Variables

Current runtime variables:

- `VITE_API_BASE`
  Base URL used by the Vue app to reach the API.
- `ORBIT_API_CORS_ORIGINS`
  Comma-separated allowed CORS origins for the API.
- `ORBIT_DEFAULT_DATASET`
  Default dataset returned by `/overview`, `/rows/*`, `/orbits`, `/retrieval/query`, `/planner/score`, and `/benchmarks/run`.
- `ORBIT_MARKETS_DATASET`
  Default dataset returned by markets-oriented endpoints.
- `ALPHAVANTAGE_API_KEY`
  Required for the Alpha Vantage market-data plugin.

Rules:

- Secrets must come from environment variables only.
- Do not hardcode keys, tokens, or local machine paths into source files.
- If a credential is missing, fail with a clear configuration error instead of silently switching to fake runtime behavior.

## Coding Standards

- Preserve the hexagonal split: contracts -> engine/AI core -> API/runtime -> UI.
- Keep domain logic out of Vue components and out of FastAPI route handlers.
- Prefer small, explicit models over untyped dictionaries when shaping new runtime payloads.
- Use atomic filesystem writes for persistent runtime state when editing existing persistence paths.
- Keep runtime behavior deterministic when fed the same local dataset inputs.
- Use ASCII by default.
- Add comments only where the code would otherwise be hard to parse.

## Security Rules

- No secrets in code, docs, JSON fixtures, or committed shell history.
- No fake auth or pretend secure behavior.
- Missing credentials must produce a clear degraded health state and a hard failure only when a privileged call is attempted.
- Avoid broad CORS defaults unless they are explicitly documented and justified.
- Treat plugin manifests and dynamic imports as trusted repo code only; do not add remote code loading.

## Production-Readiness Rules

- Do not ship runtime code that claims work was done when no durable work occurred.
- Replace scheduled/proxy/demo runtime behavior with real persistence or explicit safe failure whenever feasible.
- Prefer real adapter boundaries over hard-coded vendor assumptions.
- Keep startup, smoke, build, and test commands accurate in docs.
- Any remaining production gap must be documented in `docs/PROJECT_AUDIT.md` and `docs/IMPLEMENTATION_BACKLOG.md`.

## No Fake / Demo / Mock Runtime Policy

- Test-only mocks are allowed in test files.
- Runtime code must not silently fall back to demo credentials, fabricated external responses, or placeholder dashboards.
- Local deterministic fixtures are allowed only when they are explicit product modes, clearly labeled, and persisted truthfully.
- If a feature is not implemented for production use, document it and fail clearly instead of simulating completion.

## Definition Of Done

A change is done only when all of the following are true:

- the affected code path is implemented end-to-end
- new or changed runtime behavior is documented
- `npm run verify` passes
- startup or smoke validation was run for changed surfaces when practical
- any remaining limitation is recorded in `docs/IMPLEMENTATION_BACKLOG.md`

## How Future Agents Should Work Safely In This Repo

- Start by reading `AGENTS.md`, `docs/PROJECT_AUDIT.md`, `docs/PRODUCTION_ROADMAP.md`, and `docs/IMPLEMENTATION_BACKLOG.md`.
- Verify the current repo state before editing:
  - `git status --short`
  - `npm run verify`
- Read the touched subsystem before changing it.
- Do not replace real runtime code with stubbed or “coming soon” behavior.
- Do not overwrite user-authored data in `data/seed` or `data/artifacts` without intent and documentation.
- If you change commands, environment variables, scripts, or route behavior, update docs in the same patch.

## Files And Areas To Avoid Touching Without Strong Reason

- `data/seed/*.json`
  Canonical seed datasets; changing them affects benchmarks and tests.
- `data/demo/*`
  Reference market demo fixtures; tests assert against these.
- `data/artifacts/training/*` and `data/artifacts/experiments/*`
  Generated reference artifacts; update only if the underlying verified generation output changes intentionally.
- `tests/*`
  Do not weaken expectations to hide regressions.

## How To Verify Changes Before Completion

Minimum:

```powershell
npm run verify
```

When API behavior changes:

```powershell
npm run smoke:api
```

When seed/extract/eval flows change:

```powershell
npm run seed
npm run export:training
npm run evals
```

When container/deployment files change:

```powershell
docker compose up --build
```
