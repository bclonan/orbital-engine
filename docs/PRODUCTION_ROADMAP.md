# Production Roadmap

## Phase 0: Repo Stabilization And Truth Discovery

Goal:

- establish authoritative documentation and verify what the repo actually does

Tasks:

- create `AGENTS.md`
- audit runtime, UI, plugins, scripts, tests, and deployment assets
- document proxy behaviors and production gaps
- correct stale homepage and route assumptions

Files Likely Affected:

- `AGENTS.md`
- `docs/PROJECT_AUDIT.md`
- `docs/REQUIREMENTS.md`
- `docs/IMPLEMENTATION_BACKLOG.md`
- `docs/PHASE_PROMPTS.md`
- `index.html`

Dependencies:

- none

Acceptance Criteria:

- documentation matches observed repo state
- repo verification baseline is recorded
- direct users are no longer pointed at nonexistent ports/routes

Verification Commands:

```powershell
git status --short
npm run verify
```

Risks:

- misleading docs if written before repo inspection is complete

Rollback Notes:

- docs-only changes are safe to revert independently

## Phase 1: Core Runtime And Configuration

Goal:

- harden startup, config loading, and error reporting

Tasks:

- centralize API runtime configuration
- move CORS and default dataset selection into env-driven config
- make external plugin credentials fail clearly instead of using demo fallbacks
- improve API and frontend error surfaces

Files Likely Affected:

- `apps/api/src/orbit_api/main.py`
- `apps/api/src/orbit_api/api/routes.py`
- `apps/api/src/orbit_api/config.py`
- `plugins/market_data/alpha-vantage/provider.py`
- `apps/web/src/services/api.ts`
- `apps/web/src/views/*`
- `.env.example`

Dependencies:

- Phase 0

Acceptance Criteria:

- missing config produces actionable errors
- web users can see backend failure details
- route defaults are centrally defined

Verification Commands:

```powershell
npm run verify
npm run smoke:api
```

Risks:

- route/default changes can break UI assumptions

Rollback Notes:

- configuration refactors can be reverted without changing core math packages

## Phase 2: Real Persistence And Data Model Hardening

Goal:

- make local persistence more durable and truthful without overengineering

Tasks:

- use atomic writes for datasets, artifacts, promotions, and broker state
- persist real ingest/backfill outputs instead of returning placeholder completion messages
- document current JSON persistence limits and future database migration path

Files Likely Affected:

- `apps/api/src/orbit_api/adapters/filesystem.py`
- `apps/api/src/orbit_api/application/runtime.py`
- `apps/api/src/orbit_api/domain/ports.py`
- `plugins/execution/paper-broker/provider.py`

Dependencies:

- Phase 1

Acceptance Criteria:

- local state survives restart cleanly
- ingest/backfill endpoints perform durable work
- no endpoint claims durable completion without writing persistent output

Verification Commands:

```powershell
npm run verify
uv run --project apps/api pytest tests
```

Risks:

- artifact format changes can break callers if not documented

Rollback Notes:

- retain backward-compatible read behavior for existing artifact files where practical

## Phase 3: Core Product Flows

Goal:

- ensure the main operator paths are usable end-to-end

Tasks:

- validate overview, datasets, planner, retrieval, terminal, and paper order flows
- improve loading, empty, and error states in key Vue views
- ensure homepage links point to real app surfaces
- stabilize SPA deep-link behavior

Files Likely Affected:

- `apps/web/src/router/index.ts`
- `apps/web/src/services/api.ts`
- `apps/web/src/views/*`
- `index.html`

Dependencies:

- Phase 1
- Phase 2

Acceptance Criteria:

- a real user can reach the app and navigate the main surfaces without hitting broken links
- operator views show actionable error/loading states

Verification Commands:

```powershell
npm run verify
npm run run:api
npm run run:web
```

Risks:

- route-mode changes affect bookmarked URLs

Rollback Notes:

- preserve existing route paths even if history mode changes

## Phase 4: Integrations And Adapters

Goal:

- make plugin-based integrations safer and more operationally credible

Tasks:

- validate plugin discovery and error handling
- add configuration validation for each external adapter
- expand ingest support beyond static datasets
- document plugin contracts and extension patterns

Files Likely Affected:

- `apps/api/src/orbit_api/plugins/*`
- `plugins/market_data/*`
- `plugins/execution/*`
- `docs/live-plugins-and-terminal.md`

Dependencies:

- Phase 2

Acceptance Criteria:

- each plugin clearly advertises health, config status, and failure mode
- adapter failures surface to the UI cleanly

Verification Commands:

```powershell
npm run verify
npm run smoke:api
```

Risks:

- external APIs can be rate-limited or unavailable in CI/local smoke runs

Rollback Notes:

- keep deterministic local plugin available for offline validation

## Phase 5: UI / UX Completion

Goal:

- turn the operator console into a reliable, understandable application shell

Tasks:

- add consistent loading/error components
- improve copy and status reporting around research vs. operational modes
- reduce duplicated type declarations or generate them from backend contracts if feasible

Files Likely Affected:

- `apps/web/src/components/*`
- `apps/web/src/views/*`
- `apps/web/src/services/api.ts`
- `apps/web/src/style.css`

Dependencies:

- Phase 3

Acceptance Criteria:

- no core page fails silently
- users can tell when data is local deterministic, seeded, or externally sourced

Verification Commands:

```powershell
npm run typecheck:web
npm run build:web
```

Risks:

- UI polish can hide real product gaps if not labeled honestly

Rollback Notes:

- keep view logic changes small and route-safe

## Phase 6: Security, Auth, And Permissions

Goal:

- introduce a real security boundary before multi-user or remote deployment

Tasks:

- choose auth strategy
- add identity-aware API protection
- add authorization model for promotions, ingest, and execution actions
- tighten CORS and operational config defaults

Files Likely Affected:

- `apps/api/src/orbit_api/main.py`
- `apps/api/src/orbit_api/api/routes.py`
- new auth modules and config

Dependencies:

- Phase 1

Acceptance Criteria:

- mutating endpoints require authenticated identity
- auth failures are explicit and tested

Verification Commands:

```powershell
npm run verify
```

Risks:

- auth introduces breaking API changes for the frontend

Rollback Notes:

- stage behind configuration flags if migration must be gradual

## Phase 7: Testing And Quality Gates

Goal:

- strengthen automated confidence for changes

Tasks:

- add tests for ingest/backfill/config failure paths
- add web-level smoke or browser checks
- add linting
- add container validation

Files Likely Affected:

- `tests/*`
- `package.json`
- `apps/web/package.json`
- CI workflow files

Dependencies:

- Phases 1 through 5

Acceptance Criteria:

- critical behavior is covered by tests
- style/type/test/build/container checks are runnable in automation

Verification Commands:

```powershell
npm run verify
docker compose up --build
```

Risks:

- flaky tests if external APIs are exercised directly

Rollback Notes:

- isolate external integration tests from deterministic core tests

## Phase 8: Observability And Diagnostics

Goal:

- make runtime issues diagnosable in production

Tasks:

- structured logs
- request correlation ids
- metrics/tracing hooks
- health vs. readiness distinction

Files Likely Affected:

- API entrypoint and middleware
- runtime orchestration
- deployment docs

Dependencies:

- Phase 1

Acceptance Criteria:

- operators can trace failed requests and degraded adapters

Verification Commands:

```powershell
npm run verify
```

Risks:

- noisy logs or unstable telemetry if added without conventions

Rollback Notes:

- keep observability additive and configuration-driven

## Phase 9: Packaging, Deployment, And Release Readiness

Goal:

- turn local success into repeatable deployment

Tasks:

- add CI workflow
- validate Docker builds in automation
- document deployment topology
- add release checklist and versioning guidance

Files Likely Affected:

- `.github/workflows/*`
- `infra/docker/*`
- `docker-compose.yml`
- release docs

Dependencies:

- all prior phases

Acceptance Criteria:

- repo can be built, tested, and packaged automatically
- release steps are explicit and repeatable

Verification Commands:

```powershell
npm run verify
docker compose up --build
```

Risks:

- environment drift between local and containerized runs

Rollback Notes:

- keep local scripts working even if deployment automation evolves
