# Eval Report: workflow-remediation-traces

- Benchmark suite: `OrbitBench`
- Dataset version: `2026.04.08`

## Modes

### raw

- `mode`: raw
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.741
- `compression_ratio`: 6.86
- `token_reduction_fraction`: 0.854
- `token_reduction_x`: 6.86
- `planner_state_accuracy`: 0.333
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 1.0
- `avg_latency_ms`: 0.103
- `latency_budget_ratio`: 1.513
- `task_success`: 0.741
- `full_weight_update_required`: False
- `explicit_memory_adaptation_visible`: False

### sidecar

- `mode`: sidecar
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.963
- `compression_ratio`: 6.86
- `token_reduction_fraction`: 0.854
- `token_reduction_x`: 6.86
- `planner_state_accuracy`: 1.0
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 1.0
- `avg_latency_ms`: 0.125
- `latency_budget_ratio`: 1.513
- `task_success`: 0.963
- `full_weight_update_required`: False
- `explicit_memory_adaptation_visible`: True

### adapter

- `mode`: adapter
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.963
- `compression_ratio`: 6.86
- `token_reduction_fraction`: 0.854
- `token_reduction_x`: 6.86
- `planner_state_accuracy`: 1.0
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 1.0
- `avg_latency_ms`: 0.125
- `latency_budget_ratio`: 1.513
- `task_success`: 0.963
- `full_weight_update_required`: True
- `explicit_memory_adaptation_visible`: True

### sft

- `mode`: sft
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.963
- `compression_ratio`: 6.86
- `token_reduction_fraction`: 0.854
- `token_reduction_x`: 6.86
- `planner_state_accuracy`: 1.0
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 1.0
- `avg_latency_ms`: 0.125
- `latency_budget_ratio`: 1.513
- `task_success`: 0.963
- `full_weight_update_required`: True
- `explicit_memory_adaptation_visible`: True

## Hypotheses

- `H1` Replay and compression fidelity: **pass**
- `H2` Canonical memory cuts serving context: **pass**
- `H3` Off-orbit detection beats vector-only and heuristic baselines: **kill**
- `H4` Planner state improves long-horizon completion: **pass**
- `H5` Hybrid routing beats any single memory style on mixed workloads: **pass**
- `H6` Dynamic external memory updates help without full retraining: **pass**