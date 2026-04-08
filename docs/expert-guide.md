# Expert Guide

## What This System Actually Does

Orbit-AI Engine is an external-memory and state-interpretation layer for repeated dynamics.

In plain terms, it takes histories that contain repetition and turns them into compact reusable state objects. Instead of storing or reasoning over every row or trace as if it were entirely new, it looks for structure such as:

- repeated cycles
- feeder paths into those cycles
- sinks or fixed points
- convergence length
- current phase within a repeated pattern
- exact replay handles when algebraic compression is possible

That gives you a system that can answer questions like:

- "What family of behavior is this trace in?"
- "Where is it in the cycle right now?"
- "What usually happens next?"
- "Is this trace converging normally or drifting?"
- "Can I replay or reconstruct the prior state exactly?"

The system is not trying to replace a general-purpose model. It is giving a model a cleaner state substrate.

## Why This Exists

Most AI systems do one or more of these:

- keep raw transcript history
- summarize history into text
- embed chunks and retrieve by semantic similarity
- build entity graphs over relationships

Those approaches are useful, but they are not always good at repeated stateful behavior. If a process loops, converges, falls into a sink, or follows recurring paths, semantic similarity alone is often too weak a representation.

Orbit-AI helps where the important question is not just "what sounds similar?" but:

- "what state regime is this in?"
- "how far from convergence is it?"
- "is it following a known execution motif?"
- "is it deviating from a stable route?"

This matters for:

- agent traces
- workflow engines
- incident remediation
- deployment pipelines
- repeated test and repair loops
- observability traces
- structured operational memory

## The Mental Model

Use this system as a memory compiler.

Raw traces go in.

The compiler produces:

- canonical orbit families
- row specs for individual traces
- reconstruction contracts
- retrieval features
- planning hints
- anomaly signals
- receipts and promotion records

A model or workflow system then consumes those outputs rather than consuming only raw history.

## Core Concepts

### Orbit Family

A reusable terminal behavior class.

Examples:

- an 8-cycle of repeating states
- a 3-cycle special-case loop
- a sink that stays fixed once entered

An orbit family is the canonical memory object for repeated behavior.

### Row Spec

A compact representation of one observed trace.

It captures:

- the raw sequence
- the prefix before convergence
- the terminal component
- the cycle
- the phase offset
- convergence length
- confidence
- anomaly score

This is the main object you should think with when using the system.

### Reconstruction Contract

An exact replay handle over a finite field when supported by the data.

This is how the system avoids making unverifiable abstraction claims. If the domain supports it, the system can rebuild the original structure from a smaller basis.

### Retrieval Channels

The system compares multiple retrieval families:

- `vector`
- `graph`
- `memory`
- `hybrid`

The important one is usually `hybrid`, because it combines semantic relevance with orbit-aware constraints like family and phase.

### Planner-State Scoring

This uses the current orbit position to predict likely next states and sink risk. It is useful when an agent or operator needs guidance about what trajectory the system appears to be following.

### Promotion

This is governance for canonical memory. Once an orbit family or dataset configuration looks useful and benchmark-backed, it can be promoted with an approval note and rollback target.

## How It Works End To End

### 1. Ingestion

A dataset enters the system through local seed files or the API.

The current local representation is JSON, but that is just the first adapter.

### 2. Extraction

The orbit engine scans each row or sequence and determines:

- where repetition begins
- what the repeated component is
- whether it is a cycle or sink
- what prefix leads into it
- what the row's phase is relative to the canonical rotation
- how confident the extraction looks

Equivalent cycles are normalized into a canonical representation so the same family is not stored multiple times under different rotations.

### 3. Compression And Replay

The reconstruction layer computes basis rows and coefficients over `F19`.

If the data supports it, that creates a compact exact replay contract. This is important because it turns "we compressed the state" into "we compressed it and can prove how to rebuild it."

### 4. AI-Oriented Feature Compilation

From row specs and orbit families, the system derives features useful for AI workflows:

- orbit family
- terminal type
- phase
- convergence length
- anomaly score
- confidence
- sink risk

These are more actionable than raw text embeddings when the problem is trajectory-shaped.

### 5. Retrieval

Queries are evaluated through multiple channels.

- `vector`
  semantic-only retrieval
- `graph`
  family and structural matching without full phase-aware logic
- `memory`
  exact-state overlap proxy
- `hybrid`
  semantic scoring plus orbit-aware bonuses

The output is not just "top results." It is "how different retrieval assumptions behaved."

### 6. Planning

For a given row or ad hoc sequence, planner scoring predicts likely next states from orbit position and assigns sink risk.

This is not a free-form world simulator. It is a structured next-state helper grounded in the canonical orbit representation.

### 7. Benchmarking

The benchmark layer turns all of this into measurable claims.

It reports:

- replay exactness
- compression ratio
- token reduction
- hybrid retrieval win rate
- anomaly detection F1
- planner-state accuracy
- latency budget ratio

Without this layer, the system would be an interesting idea. With it, the system becomes falsifiable.

### 8. Governance

Operators can promote a dataset scope or specific orbit family once benchmark evidence looks acceptable.

That gives the project an approval and rollback story rather than letting the memory substrate mutate invisibly.

## How To Use It In AI Workflows

## Pattern 1: Agent Memory

Use Orbit-AI as the long-horizon execution memory for an agent.

Instead of feeding the full raw thread back into the prompt every time:

1. store prior episodes as traces
2. compile them into orbit families and row specs
3. retrieve by semantic intent plus orbit state
4. pass the model the relevant family, phase, divergence, and replay evidence

Good use cases:

- issue resolution traces
- test-fix loops
- deployment repair cycles
- repeated approval paths

What to pass into the model:

- current row spec
- top hybrid retrieval hits
- anomaly status
- planner candidates
- replay excerpt only when needed

What not to do:

- dump the entire canonical graph into the prompt every turn
- use orbit IDs alone without readable explanation
- assume a semantic question is always a state question

## Pattern 2: Workflow Orchestration

Use Orbit-AI as a state-aware sidecar for a workflow engine.

For each workflow instance:

1. encode each step as a state sequence
2. compile stable routes into orbit families
3. detect delayed convergence or unexpected sink entry
4. use planner scoring to rank likely next steps

This works best for:

- approvals
- support case routing
- remediation pipelines
- compliance review paths

## Pattern 3: Incident And Observability Memory

Represent remediation sequences or alert trajectories as traces.

Orbit-AI can then help answer:

- "is this incident following a known failure pattern?"
- "did it diverge from a normal remediation path?"
- "which prior trace converged fastest from here?"

This is especially useful when the problem is process drift rather than static search.

## Pattern 4: Code/Test/Build Loops

This is one of the strongest practical applications.

Builds, test failures, migrations, and repeated patch attempts often follow recognizable motifs.

You can use the engine to:

- detect recurring fix loops
- identify sink states like repeated failing steps
- retrieve similar repair trajectories
- rank likely next actions

## Pattern 5: Retrieval Routing

Do not think of Orbit-AI as replacing RAG.

Think of it as deciding when semantic retrieval is not enough.

A robust pattern is:

1. classify whether the query is semantic, stateful, or mixed
2. route semantic queries to vector or graph first
3. route stateful queries to hybrid retrieval and planner-state scoring
4. include replay evidence when trust matters

## How To Prompt With It

The best prompts are structured around state, not just facts.

Good prompt inputs:

- current row spec summary
- orbit family label
- phase offset
- convergence length
- anomaly reason
- top hybrid retrieval matches
- planner candidates
- replay receipt if exactness matters

Example pattern:

```text
You are assisting with a repeated workflow trace.

Current state:
- orbit family: orbit-c8-...
- phase: 3
- convergence length: 2
- anomaly: delayed convergence

Relevant prior trajectories:
- row-04: same family, lower anomaly, converged normally
- row-12: same family, same phase, similar prefix

Predicted next states:
- 13 (score 0.89)
- 4 (score 0.71)

Use this state information to recommend the next action and explain whether the process is converging normally.
```

## Extension Strategy

## 1. Add A Better Dataset

The current seed is synthetic. Real value comes from real trace domains.

Good candidates:

- CI/CD traces
- support operations
- internal agent workflows
- deployment remediation paths
- observability event chains

To extend with data:

1. create a dataset JSON matching the contract
2. add retrieval, anomaly, and planner tasks where possible
3. place it in `data/seed`
4. run `npm run seed`

## 2. Replace Local Proxy Baselines

The current `vector`, `graph`, and `memory` baselines are intentionally local scaffolds.

To extend:

- connect a real embedding retriever for `vector`
- connect a real graph retrieval layer for `graph`
- connect a production memory store or kNN-style retriever for `memory`

Keep the same contract shape so the UI and benchmark harness do not need to change.

## 3. Upgrade Storage

Current storage is JSON-backed.

Production upgrades should map cleanly to the existing ports:

- dataset repository -> Postgres or versioned object storage
- artifact store -> object storage
- promotion repository -> Postgres

Do not push storage logic into the core packages.

## 4. Improve Extraction

Today extraction is deterministic and confidence-scored.

Possible next steps:

- learned extractors
- weak supervision
- operator correction overlays
- richer transition metadata
- support for noisy multimodal state projections

If you do this, keep the explainability contract. Do not turn extraction into an opaque black box without preserving operator trust.

## 5. Extend Planning

Planner scoring is intentionally lightweight right now.

Possible upgrades:

- branch-value learning
- counterfactual trace branches
- sink-risk calibration from feedback
- policy ranking over orbit graphs

Keep the current planner response shape if possible so the UI and workflows stay stable.

## 6. Add Online Memory Evolution

This is one of the most interesting future directions.

Extensions could include:

- online orbit insertion
- merge and split workflows
- confidence recalibration
- stale motif demotion
- promotion gating from benchmark evidence

This is where the system moves from static compiled memory to adaptive compiled memory.

## Expert Recommendations

### Use It Where Dynamics Matter

If the domain has recurring state and trajectory shape, this system can be very strong.

If the domain is arbitrary prose lookup, it should remain a sidecar.

### Keep It Hybrid

Do not force every query through the orbit lens.

Use:

- vector retrieval for local semantics
- graph retrieval for relation-heavy synthesis
- orbit-aware retrieval for repeated stateful behavior

### Benchmark Before Positioning

The most common mistake would be overselling the method before stronger real-domain evaluation.

Use the benchmark harness to decide where the product truly wins.

### Keep The Prompt Small

The whole point is not to carry raw history unnecessarily.

Pass compact state objects plus replay evidence only when needed.

### Preserve Inspectability

If you add learning, keep the operator-visible state substrate.

The differentiator here is not just memory. It is memory that can be inspected, benchmarked, replayed, and governed.

## Practical Limits

This system is probably not the best primary tool for:

- open-domain factual QA
- arbitrary narrative corpora
- domains with weak recurrence
- high-noise streams with no stable attractors
- tasks where raw ordering matters more than abstraction

That is not a weakness in the design. It is part of using the system honestly.

## Where To Read Next

- [Architecture](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/architecture.md)
- [Foundational Change Log](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/foundational-change-log.md)
- [README](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/README.md)
