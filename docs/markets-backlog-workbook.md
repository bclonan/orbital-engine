# Markets Backlog Workbook

## Purpose

This workbook translates the execution blueprint into implementation epics, acceptance criteria, and dependencies.

## Epic 1: Market data and replay

### Ticket 1.1

Task:

- add historical adapter for equities and crypto

Acceptance:

- pull normalized historical bars for a configured universe
- persist immutable replayable payloads
- surface connector health in the market overview

Dependencies:

- adapter config
- symbol normalization

### Ticket 1.2

Task:

- add live replay harness

Acceptance:

- simulated live feed can replay event windows in order
- delayed data arrival can be tested

## Epic 2: Market state encoding

### Ticket 2.1

Task:

- encode OHLCV/event windows into orbit extraction inputs

Acceptance:

- one deterministic transform from market events to regime/state sequences
- transform is versioned and leakage-tested

### Ticket 2.2

Task:

- add multiscale horizons

Acceptance:

- at least one intraday and one swing horizon are supported
- extraction receipts record horizon and transform version

## Epic 3: Feature and memory layer

### Ticket 3.1

Task:

- implement real feature backfill

Acceptance:

- lag, realized volatility, spread, and orbit-derived features are generated
- offline and online feature schemas are aligned

### Ticket 3.2

Task:

- add memory consolidation review

Acceptance:

- operators can review candidate merges or stale memory objects
- promotion and rollback remain auditable

## Epic 4: Benchmark arena

### Ticket 4.1

Task:

- add market benchmark suites

Acceptance:

- naive, classical, tree, deep, foundation, and orbit-hybrid baselines can be compared
- walk-forward splits are enforced

### Ticket 4.2

Task:

- add cost-aware scorecards

Acceptance:

- fees, slippage, and turnover penalties are applied
- benchmark output includes total return, drawdown, and quality-cost-latency frontier

## Epic 5: Backtests and paper execution

### Ticket 5.1

Task:

- replace deterministic backtest proxy with event-driven simulator

Acceptance:

- fills, rejects, latency, and slippage are represented
- backtests produce reproducible receipts

### Ticket 5.2

Task:

- add paper trading adapters

Acceptance:

- paper orders can be submitted and monitored
- kill-switch logic can block orders

## Epic 6: Risk and governance

### Ticket 6.1

Task:

- implement portfolio risk engine

Acceptance:

- exposure, concentration, and drawdown controls are enforced
- kill switch is operator visible and auditable

### Ticket 6.2

Task:

- add strategy promotion gates

Acceptance:

- benchmark pass criteria required for promotion
- rollback target stored for every approved strategy/memory update

## Epic 7: Research and model integration

### Ticket 7.1

Task:

- export market training bundles

Acceptance:

- next-state, retrieval, and anomaly tasks export for market datasets
- manifests include dataset and transform version

### Ticket 7.2

Task:

- run sidecar, adapter, and SFT market experiments

Acceptance:

- experiment artifacts stored under `data/artifacts/experiments`
- validation gates produce pass/watch/kill results

## Current Repo Status

- market seed data: implemented
- market overview endpoint: implemented
- ingest/features/memory/signal/backtest/risk API surfaces: implemented as blueprint proxies
- markets UI surfaces: implemented
- validation runner: implemented
- true market adapters and event-driven execution: not yet implemented
