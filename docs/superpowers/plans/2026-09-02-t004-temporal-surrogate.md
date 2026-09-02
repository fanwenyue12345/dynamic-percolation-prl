# T004 Temporal-Surrogate Intervention Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce an auditable paired temporal-frame surrogate experiment and analysis at `tau_bond=100`.

**Architecture:** A C++ recorder generates full frames once and drives cloned walkers through chronological and deranged frame orders. A C++ reducer computes arm-specific all-run structural overlaps and velocity correlations. A Python aggregator applies the unchanged T003 estimators with a paired run-ID bootstrap.

**Tech Stack:** C++11, Python 3 standard library, Bash, Git-tracked processed CSV/JSON.

---

### Task 1: Freeze protocol and establish output boundaries

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/{README.md,config.json,PROGRESS.md,.gitignore}`
- Create: `docs/superpowers/specs/2026-09-02-t004-temporal-surrogate-design.md`

- [ ] Record the exact frames, seeds, paired-bootstrap acceptance logic, censoring policy, and raw-data boundary before any runner output exists.
- [ ] Commit these documents as the immutable T004 preregistration.

### Task 2: Prove the intervention helpers before building the recorder

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/tests/test_t004_analysis.py`
- Create: `experiments/T004_temporal_surrogate_intervention/analyze_t004.py`

- [ ] Write tests that a seeded permutation is reproducible and a derangement has no fixed indices; that a two-frame structural null is recomputed by weights; and that paired ordering requires both parity decreases.
- [ ] Run `python3 -m unittest experiments/T004_temporal_surrogate_intervention/tests/test_t004_analysis.py -v`; require failure before implementation and success after minimal estimator helpers are added.
- [ ] Commit the tests and helper implementation.

### Task 3: Record paired chronological/surrogate raw runs

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/t004_surrogate_runner.cpp`
- Create: `experiments/T004_temporal_surrogate_intervention/run_pilot.sh`

- [ ] Make the runner reject pre-existing raw directories, generate the full frame sequence once, write the exact deterministic derangement, clone initial walkers and move draws, and emit both velocity streams.
- [ ] Write metadata naming the source commit, all seeds, frame dimensions, update ordering, and surrogate algorithm.
- [ ] Compile with `g++ -std=c++11 -O2 -Wall -Wextra -pedantic`; exercise a small smoke run and validate byte counts before the frozen eight-run production command.

### Task 4: Reduce and aggregate with a paired bootstrap

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/t004_raw_reducer.cpp`
- Create: `experiments/T004_temporal_surrogate_intervention/aggregate_t004.py`

- [ ] Reduce all ordered run-pair probe overlaps and per-run correlations for both arms.
- [ ] Recompute each arm's all-distinct-run null under every common run-ID bootstrap weighting; write summary, curves, provenance, and a result report that distinguishes signature/no-signature from mechanism.
- [ ] Run the frozen `run_pilot.sh` command, the unit suite, and an independent reduced-data recomputation.

### Task 5: Publish the reproducible handoff

**Files:**
- Create: `experiments/T004_temporal_surrogate_intervention/{REPORT.md,REVIEW.md}`
- Modify: `experiments/T004_temporal_surrogate_intervention/PROGRESS.md`

- [ ] State observed decay times, bootstrap fractions, raw checksum provenance, all censoring/failures, interpretation, and limitations.
- [ ] Commit the processed evidence, push the branch, and report exact branch/commit and reproduction commands in the controller thread.
