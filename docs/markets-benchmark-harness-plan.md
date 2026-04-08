# Markets Benchmark Harness Plan

## Purpose

This document explains how to benchmark Orbit-AI in the markets profile without cheating.

## Required Baseline Families

- buy and hold
- simple moving-average or momentum baseline
- classical forecasting baseline
- tree and feature baseline
- deep sequence baseline
- foundation forecasting baseline
- orbit-hybrid baseline

The orbit-hybrid baseline must compete after:

- walk-forward splits
- fees
- slippage
- latency
- turnover penalties

## Required Markets Tracks

### Regime classification

Question:

- does orbit memory improve regime labeling and transition detection?

Metrics:

- next-state accuracy
- transition precision
- sink-entry detection

### Signal quality

Question:

- does orbit-aware context improve signal quality over strong non-orbit baselines?

Metrics:

- hit rate
- calibration
- quality-cost-latency frontier

### Anomaly detection

Question:

- does orbit memory detect off-orbit moves, delayed convergence, and sink conditions better?

Metrics:

- anomaly F1
- lead time
- false positive cost

### Backtest utility

Question:

- do any gains survive realistic execution costs?

Metrics:

- total return
- drawdown
- turnover
- sharpe-style proxy

## Current Repo Harness

Today the repo includes:

- market seed datasets
- training exporters
- mode evaluation for `raw`, `sidecar`, `adapter`, and `sft`
- validation gate checks
- report generation under `data/artifacts/experiments`

This is a proving scaffold, not a final quant stack.

## Required Next Harness Upgrades

1. real market connectors
2. true walk-forward split engine
3. event-driven simulator
4. stronger baseline adapters
5. paper-trading shadow mode

## Report Discipline

Every markets benchmark report should include:

- dataset and transform version
- horizon
- model mode
- baseline family
- fees and slippage assumptions
- latency assumption
- total return
- drawdown
- anomaly metrics
- replay evidence
- pass/watch/kill summary
