# Validation Program

## Purpose

This document translates the validation pack into repo-specific execution guidance.

The goal is simple:

- define what counts as a real win
- define what counts as a kill signal
- keep the project benchmark-first
- avoid turning a structural idea into an unfalsifiable pitch

## Positioning Boundary

Treat Orbit-AI as:

- a canonical state-memory substrate
- a replay engine
- a hybrid retrieval and planning sidecar for recurring dynamics

Do not treat it as:

- a universal replacement for transformers
- a universal replacement for vector search
- a substitute for learning in perception-heavy settings

## Validation Tracks

### Replay / Compression

Question:

- can orbit summaries preserve enough information to rebuild or faithfully answer over recurring traces?

Primary metrics:

- replay exactness
- answer fidelity vs raw-history baseline
- compression ratio
- token reduction

### Anomaly Track

Question:

- does off-orbit detection actually beat vector-only and heuristic baselines?

Primary metrics:

- anomaly F1
- precision / recall
- lead time for drift detection

### Planning Track

Question:

- does planner state built on orbit memory improve long-horizon completion?

Primary metrics:

- planner-state accuracy
- task completion
- branch ranking quality
- sink-risk calibration

### Mixed Workload Track

Question:

- does hybrid routing beat any single memory style across local, global, and stateful queries?

Primary metrics:

- quality-cost-latency frontier
- retrieval win rate
- latency budget ratio

### Continual Memory Track

Question:

- can external-memory updates help without retraining full weights?

Primary metrics:

- post-deployment write / consolidate / prune improvements
- stability after memory evolution
- no requirement for repeated full-model updates

## Repo Validation Gates

The machine-readable version lives in:

[validation-gates.yaml](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/validation-gates.yaml)

The current plain-language interpretation is:

- H1 Replay: succeed at or above 95 percent replay on structured traces; kill if below 80 percent.
- H2 Memory cost: succeed with at least 5x token reduction at equal-or-better task success; kill if below 2x or quality drops.
- H3 Anomaly: succeed with at least a 10-point F1 gain over vector-only and heuristic baselines; kill if the gain is 3 points or less.
- H4 Planning: succeed with at least 15 percent relative gain on long-horizon completion or state tracking; kill if there is no consistent gain.
- H5 Hybrid routing: succeed if hybrid is on the best aggregate quality-cost-latency frontier; kill if it shows no frontier advantage.
- H6 Continual memory: succeed if explicit memory writes and consolidation adapt the system without repeated full-weight updates; kill if model retraining is repeatedly required just to stay viable.

## Minimum Viable Demonstration

Before scaling, the system should prove all of the following in one recurring domain:

1. It can extract orbit summaries with usable confidence.
2. It can reconstruct or faithfully answer from compact state memory.
3. It can outperform at least one simpler memory baseline on a stateful task.
4. It can explain a decision through readable state objects and replay evidence.
5. It can fall back safely to vector, graph, or raw evidence when extraction is weak.

## Kill Criteria

Stop or narrow scope if any of these become persistent:

- extraction instability remains high after iteration
- synthetic wins disappear on semi-real or real traces
- hybrid routing shows no frontier advantage
- the operator burden of maintaining state objects exceeds the value returned
- the system does not reduce either token cost, debugging time, or task failure rate

## Best Initial Domains

Use domains with explicit state and repeated dynamics:

- agent traces
- workflow logs
- code/test/build loops
- incident remediation
- structured observability traces
- market-state sequences

Do not start with arbitrary open-domain prose.

## Required Benchmark Discipline

Every serious run should log:

- dataset version
- extraction version
- benchmark suite
- baseline family
- model mode
- token budget
- latency
- artifact path
- failure notes

Use the experiment matrix and model integration plan together:

- [Experiment Matrix](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/experiment-matrix.yaml)
- [Model Integration Plan](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/model-integration-plan.md)
- [Training Config Templates](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/train_configs/sidecar_eval.yaml)

## Near-Term Build Priority

The strongest near-term validation path is:

1. export training and evaluation bundles
2. plug in one real trace dataset
3. run sidecar raw-vs-orbit evaluations
4. only then move into adapter or fine-tune studies

Current repo commands:

- `npm run seed`
- `npm run export:training`
- `npm run evals`
