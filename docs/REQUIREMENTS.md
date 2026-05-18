# Requirements

## Product Summary

Orbit-AI Engine is a full-stack system for analyzing repeated sequence dynamics, converting them into compact orbit memory structures, benchmarking retrieval/planner quality, and exposing those results to operators through API and UI surfaces. It also includes an adjacent market/plugin workbench for applying the same substrate ideas to market data and paper execution.

## Target Users

- research engineers working on repeated-sequence or workflow-memory systems
- platform engineers validating retrieval/planner/anomaly substrates
- operators exploring market-data condensation and paper execution workflows
- future agents or developers extending the runtime, plugins, and evaluation stack

## Core Jobs To Be Done

- ingest structured sequence datasets
- extract canonical orbit families and row specs
- reconstruct original sequences deterministically when supported
- compare retrieval baseline families
- score likely next states and sink risk
- generate training/evaluation artifacts
- inspect datasets, rows, orbits, benchmarks, and promotions through the UI
- fetch market bars from pluggable providers
- condense live or local market data into orbit states
- submit and track paper orders against marked prices

## Functional Requirements

- expose health and overview API endpoints
- load datasets from persistent storage
- import datasets through HTTP or local seed flow
- compute orbit classes, row specs, anomaly scores, and reconstruction contracts
- run benchmark reports against dataset tasks
- support retrieval queries across vector, graph, memory, and hybrid families
- score planner candidates for stored rows or ad hoc sequences
- persist promotions with rollback references
- load market-data and execution plugins dynamically from local manifests
- provide plugin health and paper broker portfolio/order flows
- present all major runtime surfaces in the Vue operator application

## Non-Functional Requirements

- deterministic results for deterministic inputs
- buildable and testable from a fresh local checkout
- explicit configuration via environment variables
- graceful failure when external adapters are misconfigured or unavailable
- durable local persistence for runtime state
- thin UI that does not reimplement backend business logic

## Data Requirements

- dataset metadata with stable ids, versions, field, row count, column count, and domain
- row sequences as ordered integer state lists
- retrieval, anomaly, and planner tasks where available
- runtime artifacts and receipts persisted under `data/artifacts`
- paper broker state persisted locally

## Integration Requirements

- HTTP API for web app access
- plugin contract for market-data providers
- plugin contract for execution providers
- optional Alpha Vantage integration via `ALPHAVANTAGE_API_KEY`
- public Coinbase market-data access without credentials

## Security Requirements

- secrets must not be committed
- privileged integrations must read credentials from environment variables
- configuration failure must be explicit
- mutating operational endpoints should eventually be protected by authentication and authorization

## Production Constraints

- no fake runtime completion behavior
- no placeholder dashboards or pretend integrations
- test mocks allowed only in tests
- local deterministic demo data is acceptable only as an explicit local mode, not as a hidden fallback

## Unknowns And Assumptions

- Assumption: the primary current deployment target is trusted local or small-team use, because there is no auth or multi-user model.
- Assumption: the market workbench is exploratory and local-first, not yet approved for real-money execution.
- Unknown: intended long-term persistent store, if any, beyond filesystem JSON.
- Unknown: intended production hosting environment and reverse-proxy strategy for SPA rewrites.
- Unknown: whether frontend contract types should be generated from backend schemas in a later phase.
