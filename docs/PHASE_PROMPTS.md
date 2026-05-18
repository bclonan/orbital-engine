# Phase Prompts

## Phase 0 Prompt

Read `AGENTS.md`, `docs/PROJECT_AUDIT.md`, `docs/PRODUCTION_ROADMAP.md`, and `docs/IMPLEMENTATION_BACKLOG.md` first. Inspect the full repo structure, verify commands, and update the audit docs if reality drifted. Do not invent features. Do not label proxy logic as production-complete. Run `git status --short` and `npm run verify` before reporting.

## Phase 1 Prompt

Read `apps/api/src/orbit_api/main.py`, `apps/api/src/orbit_api/api/routes.py`, `apps/web/src/services/api.ts`, the relevant plugin providers under `plugins/market_data`, and `.env.example`. Centralize runtime configuration, remove demo credential fallbacks, and improve frontend/backend error reporting. Do not add fake fallback behavior. Run `npm run verify` and `npm run smoke:api` before reporting.

## Phase 2 Prompt

Inspect `apps/api/src/orbit_api/application/runtime.py`, `apps/api/src/orbit_api/adapters/filesystem.py`, `apps/api/src/orbit_api/domain/ports.py`, and `plugins/execution/paper-broker/provider.py`. Make ingest/backfill perform durable work, harden local persistence with atomic writes, and update docs. Do not replace persistence with stubs. Run `npm run verify` and the affected API tests before reporting.

## Phase 3 Prompt

Inspect `apps/web/src/router/index.ts`, `apps/web/src/services/api.ts`, `apps/web/src/views/*`, and root `index.html`. Make the core app shell functional for real users: correct links, fix deep-link behavior, and add loading/error states on critical pages. Do not add dead routes or placeholder views. Run `npm run typecheck:web` and `npm run build:web` before reporting.

## Phase 4 Prompt

Inspect `apps/api/src/orbit_api/plugins/*` and `plugins/*`. Improve plugin health semantics, config validation, and adapter failure handling. Keep the deterministic local plugin explicit, but do not let external adapters silently pretend to work. Run `npm run verify` and any focused adapter tests before reporting.

## Phase 5 Prompt

Inspect the main Vue views and shared components. Improve clarity, empty states, and operator feedback without reimplementing backend logic in the frontend. Preserve the repo’s visual language unless you are intentionally improving it. Run `npm run typecheck:web` and `npm run build:web` before reporting.

## Phase 6 Prompt

Inspect API entrypoints and mutating routes. Design and begin implementing authentication and authorization for promotions, ingest, feature backfill, memory extraction, and paper-order actions. Do not fake auth. If credentials or identity infrastructure are missing, fail clearly and document the blocker. Run `npm run verify` before reporting.

## Phase 7 Prompt

Inspect `tests/*`, `package.json`, `scripts/*`, and any CI config. Add or improve tests for critical runtime flows, frontend smoke coverage where practical, and quality-gate scripts. Do not loosen assertions to hide regressions. Run the full verification suite before reporting.

## Phase 8 Prompt

Inspect API startup and runtime orchestration. Add structured logging, correlation ids, and clearer health/readiness boundaries. Keep observability additive and configuration-driven. Run `npm run verify` before reporting.

## Phase 9 Prompt

Inspect `infra/docker/*`, `docker-compose.yml`, repo scripts, and any CI files. Improve packaging and release readiness without breaking local development. Validate container builds and update docs with exact release/verification commands. Run `npm run verify` and `docker compose up --build` if the environment allows before reporting.
