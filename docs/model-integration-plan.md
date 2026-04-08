# Model Integration Plan

## Goal

This plan explains how to use Orbit-AI Engine to:

- augment an AI model at inference time
- fine-tune or adapter-tune a model with orbit-aware features
- benchmark whether the orbit substrate actually improves outcomes
- extend the current scaffold into a serious evaluation program

The objective is not to claim that Orbit-AI replaces a foundation model. The objective is to test whether orbit-aware memory improves:

- long-horizon state tracking
- retrieval quality on repeated dynamics
- anomaly detection
- next-state planning
- token efficiency
- replayability and operator trust

## Integration Modes

### Mode 1: Inference-Time Sidecar

This is the first and safest integration.

The model remains unchanged. Orbit-AI acts as an external memory and structured state layer.

Flow:

1. ingest traces into Orbit-AI
2. compile orbit families, row specs, and replay contracts
3. retrieve orbit-aware context at inference time
4. pass compact state features into the model prompt
5. use planner-state scoring and anomaly outputs as structured tools

Use this first because:

- it is cheap
- it is reversible
- it tests value without retraining
- it matches the core thesis of editable external memory

### Mode 2: Feature-Conditioned Fine-Tuning

The base model is fine-tuned using orbit-derived features as part of the training input.

Example training sample:

- raw trace excerpt
- current row spec summary
- orbit family
- phase
- convergence length
- anomaly status
- task label or next-action target

This tests whether the model learns to use the orbit substrate more effectively than prompt-only conditioning.

Use this second because:

- it costs more
- it requires stronger data quality
- it should only happen after the sidecar value is visible

### Mode 3: Adapter-Tuned Routing / Scoring

Do not tune the whole model first.

Tune only:

- retrieval routing
- anomaly calibration
- planner ranking
- answer formatting grounded in orbit evidence

This is often the best medium-term path because it preserves the explicit memory layer while improving how the model consumes it.

### Mode 4: Joint Orbit-Aware Research Track

This is the long-range option.

Train a model or adapter stack to reason over:

- orbit families
- phase-conditioned context
- replay evidence
- counterfactual trajectory branches

This belongs in the research track, not the first production milestone.

## Recommended Execution Order

1. Sidecar inference integration
2. Strong benchmark harness
3. Adapter-based routing or planner tuning
4. Feature-conditioned supervised fine-tuning
5. Research experiments on learned orbit-aware policies

## What To Train On

The best datasets are trace-like and stateful.

Priority domains:

- CI/CD failure and repair traces
- agent tool-use episodes
- issue-resolution workflows
- incident remediation paths
- support escalation processes
- observability event chains

Avoid starting with:

- arbitrary prose QA
- broad open-domain corpora
- weakly repetitive datasets

## Dataset Construction Plan

Each training example should have four layers.

### Layer 1: Raw Evidence

- original trace text
- tool call sequence
- state transitions
- attached artifacts if relevant

### Layer 2: Orbit Features

- orbit family ID
- terminal type
- phase offset
- convergence length
- anomaly score
- confidence
- sink risk

### Layer 3: Retrieval Context

- top vector hits
- top graph hits
- top memory hits
- top hybrid hits

### Layer 4: Labels

Depending on task:

- next action
- next state
- anomaly label
- retrieval relevance labels
- outcome success or failure
- human preference between answers

## Training Objectives

### Objective A: Better Next-State Prediction

Task:

- predict the next state or best next action

Compare:

- raw trace only
- raw trace + vector retrieval
- raw trace + orbit features
- raw trace + hybrid retrieval + planner-state context

Target:

- measurable lift in next-state accuracy or action ranking quality

### Objective B: Better Memory Retrieval

Task:

- retrieve the most useful prior traces for the current state

Compare:

- vector-only
- graph-only
- memory-only
- hybrid
- hybrid plus model reranking

Target:

- higher precision on stateful queries
- stable win rate over vector-only

### Objective C: Better Anomaly Recognition

Task:

- detect off-orbit deviation or sink-risk conditions

Compare:

- rules baseline
- vector baseline
- orbit-only features
- orbit-aware model with structured input

Target:

- anomaly F1 at or above the v2 threshold

### Objective D: Lower Token Cost With Stable Quality

Task:

- complete long-horizon tasks with compact memory instead of raw context

Compare:

- long-context raw prompt
- summary memory
- vector-RAG memory
- orbit-compiled memory

Target:

- lower token cost without task-quality collapse

## Model Options

### Production-Friendly First Models

- strong API model with tool support for sidecar testing
- small or medium open model for controlled offline experiments
- instruction-tuned open model for adapter-based tests

### Training-Friendly Open Model Path

Good experimental categories:

- compact instruct models for quick iteration
- medium models for adapter tuning
- larger open models only after the benchmark harness is mature

The key is not the specific brand first. The key is to lock the benchmark and supervision format before scaling the model.

## Concrete Integration Architecture

```mermaid
flowchart LR
    A["Raw Traces / Episodes"] --> B["Orbit-AI Compiler"]
    B --> C["Row Specs + Orbit Families"]
    B --> D["Replay Contracts"]
    C --> E["Feature Builder"]
    E --> F["Training Dataset Builder"]
    F --> G["Model Fine-Tune / Adapter Train"]
    C --> H["Inference Retrieval Sidecar"]
    H --> I["Prompt / Tool Context"]
    G --> J["Benchmark Harness"]
    H --> J
    J --> K["Win/Loss Analysis"]
```

## Benchmark Program For True Testing

The benchmark must answer whether Orbit-AI is truly helping, not just producing elegant metadata.

### Required Benchmark Families

- vector baseline
- graph baseline
- memory-store baseline
- hybrid orbit baseline
- long-context baseline
- orbit-aware model baseline
- orbit-aware fine-tuned or adapter-tuned model

### Required Benchmark Suites

#### Suite 1: OrbitBench

Use for:

- replay exactness
- phase tracking
- anomaly detection
- next-state prediction

#### Suite 2: Agent Memory

Use for:

- long-horizon recall
- repeated failure loop handling
- branch decision quality
- token efficiency

#### Suite 3: Workflow Planning

Use for:

- next-state prediction
- convergence speed
- sink-risk avoidance
- action ranking

#### Suite 4: Long-Context Compression

Use for:

- raw long-context vs orbit-compiled context
- answer quality under token budget
- robustness under length growth

## Experimental Matrix

Every benchmark run should log:

- dataset version
- extraction config version
- retrieval config version
- benchmark suite
- model name
- model mode
  raw, sidecar, adapter, fine-tuned
- prompt template version
- token budget
- latency
- judge method
- artifact path

## Pass / Fail Criteria

Treat the integration as successful only if it wins on at least two high-value axes without catastrophic regressions.

Recommended primary gates:

- replay exactness stays near perfect on structured traces
- hybrid retrieval beats vector-only on stateful tasks
- planner-state accuracy improves over baseline
- anomaly detection F1 is not worse than strong heuristic baselines
- token use drops materially without task quality collapse

Suggested hard fail conditions:

- orbit features do not improve any benchmark suite
- extraction instability creates too much operator correction burden
- fine-tuning only helps on synthetic data
- latency overhead cancels quality gains

## Implementation Plan In This Repo

### Phase 1: Sidecar Evaluation

Add:

- benchmark dataset builder from real traces
- export of orbit features to training-ready JSONL
- prompt templates for orbit-aware inference
- evaluation runner comparing raw vs orbit-aware prompts

Deliverables:

- reproducible JSONL training and eval sets
- sidecar win/loss report

### Phase 2: Adapter Training

Add:

- supervised examples for next-state prediction
- preference or ranking data for retrieval usefulness
- adapter training config
- offline evaluation runner

Deliverables:

- adapter checkpoints
- benchmark delta report

### Phase 3: Fine-Tune Study

Add:

- feature-conditioned instruction tuning dataset
- train and eval manifests
- ablation runs

Deliverables:

- tuned model variants
- side-by-side benchmark results

### Phase 4: Research Extensions

Add:

- online orbit merge and split experiments
- policy learning over orbit graphs
- counterfactual branch memory tests

Deliverables:

- research notebook results
- go/no-go recommendation

## How To Extend The Current Codebase

### Add A Training Exporter

Recommended location:

- `packages/ai-core/src/orbit_ai/training_export.py`

Purpose:

- convert rows, retrieval hits, planner outputs, and labels into JSONL examples

Suggested output schemas:

- `next_state_prediction`
- `retrieval_rerank`
- `anomaly_classification`
- `agent_response_conditioned_on_orbit_state`

### Add Benchmark Runner Modules

Recommended location:

- `packages/ai-core/src/orbit_ai/evals/`

Suggested modules:

- `orbitbench.py`
- `agent_memory_eval.py`
- `planning_eval.py`
- `compression_eval.py`

### Add Training Configs

Recommended location:

- `benchmarks/train_configs/`

Suggested files:

- `sidecar_eval.yaml`
- `adapter_train.yaml`
- `sft_orbit_features.yaml`

The repo now includes starter config templates here:

- [sidecar_eval.yaml](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/train_configs/sidecar_eval.yaml)
- [adapter_train.yaml](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/train_configs/adapter_train.yaml)
- [sft_orbit_features.yaml](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/train_configs/sft_orbit_features.yaml)

### Add Result Artifacts

Recommended location:

- `data/artifacts/experiments/`

Store:

- run manifests
- metric summaries
- prompt versions
- model metadata
- qualitative review sets

## Expert Recommendation

If the goal is to truly test whether this matters:

1. keep the first model integration inference-only
2. benchmark on real traces before training
3. only train after the sidecar shows value
4. tune small scoped components before full-model tuning
5. preserve the explicit orbit substrate even if a trained model improves consumption of it

That gives you the cleanest path to finding out whether Orbit-AI is genuinely useful or just structurally elegant.

## Best Next Build Step

The highest-value next implementation is:

- add a training-data exporter
- add real trace datasets
- add sidecar raw-vs-orbit benchmark runners

That will give you the evidence needed before investing in full training.

For the explicit prove-or-kill gates that should govern those experiments, read:

[Validation Program](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/validation-program.md)
