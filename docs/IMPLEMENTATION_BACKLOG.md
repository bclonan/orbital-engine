# Implementation Backlog

## P0

- `OE-001`
  Title: Correct stale homepage and broken route assumptions
  Priority: P0
  Type: bug
  Description: Replace the unrelated `Theorium AI` homepage content and wrong localhost links with actual Orbit-AI Engine navigation and route-safe links.
  Acceptance Criteria: Root homepage describes this repo, points to real ports/routes, and no longer leads users into guaranteed `Not Found` pages.
  Verification Command: `npm run build:web`
  Status: completed

- `OE-002`
  Title: Make frontend deep links route-safe
  Priority: P0
  Type: bug
  Description: Prevent static-hosted deep links from failing by using a route strategy compatible with current deployment assets.
  Acceptance Criteria: Direct navigation to core app surfaces works without server rewrite config.
  Verification Command: `npm run build:web`
  Status: completed

- `OE-003`
  Title: Remove Alpha Vantage demo-key fallback
  Priority: P0
  Type: security
  Description: Stop using a vendor demo key as hidden runtime behavior and replace it with explicit configuration validation.
  Acceptance Criteria: Missing `ALPHAVANTAGE_API_KEY` yields degraded health and a clear runtime error on use.
  Verification Command: `npm run test:api`
  Status: completed

- `OE-004`
  Title: Centralize runtime configuration
  Priority: P0
  Type: refactor
  Description: Move API defaults such as CORS origins and default dataset ids into a single config module.
  Acceptance Criteria: Main app and routes consume shared config values, and documented env vars match runtime code.
  Verification Command: `npm run verify`
  Status: completed

- `OE-005`
  Title: Improve frontend API error visibility
  Priority: P0
  Type: bug
  Description: Surface backend error details to the UI and add loading/error states to critical operator views.
  Acceptance Criteria: Core pages do not fail silently and show actionable failure messages.
  Verification Command: `npm run typecheck:web`
  Status: completed

## P1

- `OE-006`
  Title: Make ingest endpoint perform durable work
  Priority: P1
  Type: feature
  Description: Replace scheduled-only ingest responses with persisted fetched data and imported sequence rows.
  Acceptance Criteria: Ingest writes durable artifacts and refreshes a dataset snapshot from real plugin data.
  Verification Command: `npm run test:api`
  Status: completed

- `OE-007`
  Title: Make feature backfill endpoint persist derived features
  Priority: P1
  Type: feature
  Description: Persist real derived feature records instead of returning a synthetic count only.
  Acceptance Criteria: Feature backfill writes a durable artifact containing derived records and returns the actual count.
  Verification Command: `npm run test:api`
  Status: completed

- `OE-008`
  Title: Add atomic writes to local persistence
  Priority: P1
  Type: refactor
  Description: Harden JSON-backed repositories and plugin state writes against partial writes.
  Acceptance Criteria: Dataset, artifact, promotion, and broker state writes use temp-file replacement.
  Verification Command: `npm run test:api`
  Status: completed

- `OE-009`
  Title: Add environment example and config docs
  Priority: P1
  Type: docs
  Description: Document runtime variables in a checked-in example file and keep docs aligned.
  Acceptance Criteria: `.env.example` exists and matches code/documentation.
  Verification Command: `Get-Content .env.example`
  Status: completed

## P2

- `OE-010`
  Title: Replace proxy market backtest summary with true simulator
  Priority: P2
  Type: feature
  Description: Replace heuristic return/sharpe outputs with a real event-driven or walk-forward simulator.
  Acceptance Criteria: Backtest outputs are derived from actual time-series progression, fees, and slippage handling.
  Verification Command: `npm run test:api`
  Status: planned

- `OE-011`
  Title: Replace heuristic risk view with account-aware risk model
  Priority: P2
  Type: feature
  Description: Compute risk from portfolio/account state and market data rather than orbit-density heuristics alone.
  Acceptance Criteria: Risk outputs reflect actual positions, exposure, PnL, and configurable limits.
  Verification Command: `npm run test:api`
  Status: planned

- `OE-012`
  Title: Add CI workflow
  Priority: P2
  Type: infra
  Description: Run verify/build checks automatically in GitHub Actions.
  Acceptance Criteria: Repo has a CI workflow that runs on pushes and pull requests.
  Verification Command: `Get-ChildItem .github\\workflows`
  Status: planned

- `OE-013`
  Title: Add authentication and authorization
  Priority: P2
  Type: security
  Description: Protect mutating endpoints before remote or shared deployment.
  Acceptance Criteria: Promotions, ingest, backfill, and paper-order endpoints require authenticated identity with policy checks.
  Verification Command: `npm run verify`
  Status: planned

- `OE-014`
  Title: Stabilize generated benchmark and eval artifacts
  Priority: P2
  Type: refactor
  Description: Remove or isolate wall-clock timing fields from tracked generated artifacts so reruns do not create noisy diffs.
  Acceptance Criteria: `npm run export:training` and `npm run evals` produce stable tracked outputs when domain logic is unchanged.
  Verification Command: `npm run export:training && npm run evals`
  Status: planned
