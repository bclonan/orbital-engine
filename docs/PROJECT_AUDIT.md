# Project Audit

## What The Project Currently Does

Orbit-AI Engine ingests sequence datasets, extracts repeating orbit families, builds deterministic row specs and replay contracts, benchmarks retrieval/planning/anomaly behavior, exposes that state through a FastAPI API, and renders operator workflows in a Vue application. The repo also includes a plugin rack for market-data feeds and a local paper broker.

## What Is Implemented

- Deterministic sequence orbit extraction and modular reconstruction.
- Shared schema layer for datasets, rows, orbits, planning, retrieval, markets, paper trading, and promotions.
- FastAPI runtime with routes for:
  - health
  - overview
  - datasets and row inspection
  - retrieval comparison
  - planner scoring
  - benchmark execution
  - promotions
  - market overview
  - direct market orbitization and backtesting
  - plugin listing and health
  - terminal overview
  - paper portfolio and paper orders
  - ingest, feature backfill, and memory extraction
- Filesystem-backed persistence for datasets, artifacts, promotions, and paper broker state.
- Vue operator surfaces for overview, terminal, markets, datasets, orbits, planner, retrieval, benchmarks, backtests, risk, and governance.
- Seed datasets and reproducible demo-market fixtures.
- Automated tests covering API, engine, evaluation export/reporting, and market demo regression.
- Dockerfiles and docker-compose for API and web startup.

## What Is Incomplete

- No relational database or migration system; persistence is still JSON-file based.
- No authentication, authorization, user identity, or multi-tenant access model.
- No CI/CD workflows in `.github/workflows`.
- No Python linting or frontend linting gates.
- No structured logging, metrics, tracing, or alerting.
- No deployment manifests beyond local Dockerfiles and compose.
- No request-level rate limiting, quota handling, or audit security model.
- Several market-oriented endpoints still use proxy logic rather than capital-bearing execution logic:
  - market overview connectors are descriptive, not live connector registries
  - backtest summary uses runtime heuristics rather than a full event-driven simulator
  - risk state is derived from orbit/anomaly density rather than broker/account telemetry

## What Is Broken

No hard failures remain in the currently verified paths:

- `npm run verify`
- `npm run seed`
- `npm run export:training`
- `npm run evals`
- API startup plus `npm run smoke:api`

Recently fixed in this pass:

- stale root homepage content and wrong links
- SPA deep-link `Not Found` behavior for local/static use
- generic frontend API error reporting
- Alpha Vantage demo-key fallback behavior
- broken PowerShell API/script import paths outside pytest

## What Is Risky

- Current dataset/artifact storage uses local JSON writes without strong concurrency guarantees or database integrity protections.
- Dynamic plugin loading assumes all code under `plugins/` is trusted and valid.
- Some runtime features can look more production-complete in the UI than they truly are unless the docs clearly differentiate real local implementations from proxy logic.
- Paper-broker state is local-file durable, not transactional, and not safe for concurrent writers.
- Market ingest and backfill workflows are early-stage and currently local-workstation oriented.

## What Appears Unused Or Underused

- `docs/markets-backlog-workbook.md`
- `docs/markets-benchmark-harness-plan.md`
- `docs/model-integration-plan.md`
- `notebooks/*`

These files are useful reference material but are not currently enforced by scripts or runtime checks.

## What Is Duplicated

- Some narrative documentation overlaps across `README.md`, `docs/architecture.md`, `docs/expert-guide.md`, and market-specific docs.
- Frontend TypeScript types in `apps/web/src/services/api.ts` duplicate backend Pydantic contracts manually.
- Runtime benchmark and market docs repeatedly refer to demo/profile paths that should be consolidated around authoritative production guidance.

## What Is Fake / Demo / Placeholder Runtime Behavior

- `demo-market-data` is an explicit deterministic local plugin. This is acceptable only as a clearly-labeled local mode.
- Market overview connector status objects are synthesized rather than sourced from actual connector registrations.
- `backtest_run` in the API runtime is a heuristic proxy, not a true event-driven portfolio simulator.
- `risk_portfolio` is a heuristic risk summary based on orbit sink density and anomaly scores, not account or broker telemetry.
- Benchmark scorecard notes explicitly say the current vector/graph/memory baselines are local proxy baselines.

## What Must Be Productionized

- Replace or clearly isolate proxy market overview, backtest, and risk logic.
- Add real deployment automation and CI/CD.
- Introduce stronger persistence if this moves beyond single-user local operation.
- Add authn/authz before exposing the runtime beyond trusted local use.
- Add logging, metrics, and error correlation.

## Major Technical Debt

- Manual duplication of backend models in frontend TypeScript.
- Local JSON persistence in code paths that act like operational systems.
- Generated evaluation artifacts include measured latency values, which creates avoidable diff churn across reruns.
- Sparse smoke coverage for full app startup and cross-process dev flow.
- No formal release pipeline or container validation tests.

## Security Concerns

- No authentication or authorization.
- Dynamic plugin execution trusts repo-local Python code.
- No secret management beyond environment variables.
- No audit model for paper order actions other than local file receipts.

## Data Model Concerns

- Seed datasets are synthetic or semi-real and not sufficient for external performance claims.
- Market and workflow datasets mix demonstration and benchmark roles.
- There is no schema version enforcement beyond metadata strings.
- There is no database-level integrity model or migration history.

## UX Concerns

- Core entry routes now resolve correctly through hash-based app links, but bookmarked non-hash deep links from older docs may still be stale.
- The overview, terminal, and markets views now show loading/error states, but most secondary views still assume successful API responses.
- The operator app surfaces advanced concepts and still lacks stronger onboarding/progressive disclosure for new users.

## Deployment Concerns

- Hash routing removes the immediate need for SPA rewrite rules in static/local hosting, but broader deployment topology is still undocumented.
- No CI workflow to validate Docker builds, tests, or type checks on change.
- No production environment templates beyond ad hoc variables.
- No health/readiness distinction or deployment-time config validation.
