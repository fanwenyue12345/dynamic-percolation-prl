# T004 Temporal-Surrogate Completion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute the frozen eight-pair temporal-surrogate protocol and produce auditable arm-specific reduced data, checksums, paired bootstrap outcome, and reproducible report.

**Architecture:** Keep the already frozen recorder and its raw-file format unchanged. Add a reducer that computes the fixed-probe kernel all-origin cross-run products and velocity correlations per arm, and an aggregation entry point that checks raw metadata/checksums, executes the frozen paired bootstrap, writes machine-readable outputs, and reports only the preregistered signature.

**Tech Stack:** C++17 recorder/reducer, Python 3 standard library analysis, `unittest`, SHA-256 command-line verification.

---

### Task 1: Specify and test raw reduction

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/t004_raw_reducer.cpp`
- Modify: `experiments/T004_temporal_surrogate_intervention/tests/test_t004_analysis.py`

- [x] **Step 1: Write failing contract tests** for the reducer output schema and for two-arm aggregation rejecting mismatched run IDs.
- [x] **Step 2: Run the unit suite** and confirm it fails because the reducer/aggregation interfaces do not yet exist.
- [x] **Step 3: Implement the minimal reducer** that reads all eight ignored paired raw runs, computes the specified five-component fixed-probe products for every ordered run pair in chronological and surrogate frame orders plus both arms' within-run velocity correlations, and writes a deterministic CSV.
- [x] **Step 4: Run the reducer against run 01** and verify it writes the fixed schema for both arms.

### Task 2: Specify and test paired aggregation

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/aggregate_t004.py`
- Modify: `experiments/T004_temporal_surrogate_intervention/analyze_t004.py`
- Modify: `experiments/T004_temporal_surrogate_intervention/tests/test_t004_analysis.py`

- [x] **Step 1: Write failing contract tests** for a deterministic paired bootstrap and its joint structural/return acceptance logic.
- [x] **Step 2: Run the unit suite** and confirm the missing aggregation interface is the failure.
- [x] **Step 3: Implement the minimal aggregation** that validates all eight records, records arm-specific SHA-256 checksums, recomputes each arm's all-distinct-run null in every paired run-ID bootstrap, preserves censoring, and emits CSV/JSON/report outputs.
- [x] **Step 4: Run the full unit suite** and confirm all contract tests pass.

### Task 3: Generate, reduce, aggregate, and preserve provenance

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/run_pilot.sh`
- Create: `experiments/T004_temporal_surrogate_intervention/data/processed/reduced/tau100_runNN.csv` (ignored/generated)
- Create: `experiments/T004_temporal_surrogate_intervention/data/processed/provenance.json`
- Create: `experiments/T004_temporal_surrogate_intervention/tables/condition_curves.csv`
- Create: `experiments/T004_temporal_surrogate_intervention/tables/paired_bootstrap.csv`
- Create: `experiments/T004_temporal_surrogate_intervention/tables/decay_summary.csv`
- Create: `experiments/T004_temporal_surrogate_intervention/tables/preregistered_outcome.txt`

- [x] **Step 1: Compile the frozen recorder with the pinned source identity** and generate only missing raw runs 02–08; retain run 01 without overwriting it.
- [x] **Step 2: Reduce runs 01–08** and verify each raw record has the required metadata, dimensions, derangement, and paired-arm checksums.
- [x] **Step 3: Aggregate the two arms** using the frozen 2,000-resample paired bootstrap and record all observed times, draws, and censoring.
- [x] **Step 4: Run exact reproduction commands from a clean processed-output state only** (without deleting or overwriting raw files) and confirm outputs are deterministic.

### Task 4: Document, verify, commit, and push

**Files:**
- Modify: `experiments/T004_temporal_surrogate_intervention/README.md`
- Modify: `experiments/T004_temporal_surrogate_intervention/PROGRESS.md`

- [x] **Step 1: Document the final protocol, outputs, exact reproduction command, observed censoring/failures, and narrow interpretation boundary.**
- [x] **Step 2: Run the full unit suite and a fresh aggregation verification; inspect Git status/diff to exclude ignored raw data and build artifacts.**
- [ ] **Step 3: Commit the intended scripts, processed products, provenance, documentation, and progress file; push the agent branch without force.**
