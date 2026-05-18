# Eval Report: market-regime-traces

- Benchmark suite: `OrbitBench`
- Dataset version: `2026.04.08`

## Modes

### raw

- `mode`: raw
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.625
- `compression_ratio`: 6.7
- `token_reduction_fraction`: 0.851
- `token_reduction_x`: 6.7
- `planner_state_accuracy`: 0.333
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 0.653
- `avg_latency_ms`: 0.168
- `latency_budget_ratio`: 0.967
- `task_success`: 0.625
- `full_weight_update_required`: False
- `explicit_memory_adaptation_visible`: False

### sidecar

- `mode`: sidecar
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.796
- `compression_ratio`: 6.7
- `token_reduction_fraction`: 0.851
- `token_reduction_x`: 6.7
- `planner_state_accuracy`: 1.0
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 0.5
- `avg_latency_ms`: 0.131
- `latency_budget_ratio`: 0.967
- `task_success`: 0.796
- `full_weight_update_required`: False
- `explicit_memory_adaptation_visible`: True

### adapter

- `mode`: adapter
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.796
- `compression_ratio`: 6.7
- `token_reduction_fraction`: 0.851
- `token_reduction_x`: 6.7
- `planner_state_accuracy`: 1.0
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 0.5
- `avg_latency_ms`: 0.131
- `latency_budget_ratio`: 0.967
- `task_success`: 0.796
- `full_weight_update_required`: True
- `explicit_memory_adaptation_visible`: True

### sft

- `mode`: sft
- `replay_exactness`: 1.0
- `answer_fidelity`: 0.796
- `compression_ratio`: 6.7
- `token_reduction_fraction`: 0.851
- `token_reduction_x`: 6.7
- `planner_state_accuracy`: 1.0
- `sink_risk_calibration`: 1.0
- `retrieval_precision`: 0.889
- `anomaly_f1`: 0.5
- `avg_latency_ms`: 0.131
- `latency_budget_ratio`: 0.967
- `task_success`: 0.796
- `full_weight_update_required`: True
- `explicit_memory_adaptation_visible`: True

## Hypotheses

- `H1` Replay and compression fidelity: **kill**
- `H2` Canonical memory cuts serving context: **pass**
- `H3` Off-orbit detection beats vector-only and heuristic baselines: **kill**
- `H4` Planner state improves long-horizon completion: **pass**
- `H5` Hybrid routing beats any single memory style on mixed workloads: **pass**
- `H6` Dynamic external memory updates help without full retraining: **pass**