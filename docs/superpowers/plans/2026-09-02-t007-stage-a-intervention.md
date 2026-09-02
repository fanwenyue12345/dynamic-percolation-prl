# T007 Stage A Intervention Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Measure the finite-horizon causal transport consequence of a single walker-centred topology-changing renewal event with a paired, RNG-coupled no-op counterfactual.

**Architecture:** A standalone, provenance-pinned C++ runner reproduces the production local-MC update and walker rules, searches an unmodified reference history for prespecified event classes, and forks the complete state immediately after consuming the chosen update's random variables. A Python analysis groups all within-run trials by independent run ID, applies the frozen bootstrap and null analyses, and never starts Stage B.

**Tech Stack:** C++17 standard library, Python 3 standard library, `unittest`.

---

### Task 1: Effect-blind event-count scout

**Files:**
- Create: `experiments/T007_paired_effective_renewal/scout_event_counts.cpp`
- Create: `experiments/T007_paired_effective_renewal/run_scout.py`
- Create: `experiments/T007_paired_effective_renewal/tests/test_t007_runner.py`

- [ ] **Step 1: Write a failing classifier test** for exact gain, loss, and neutral classifications on a periodic toy lattice.
- [ ] **Step 2: Run the test** with `python3 -m unittest experiments/T007_paired_effective_renewal/tests/test_t007_runner.py -v`; it must fail before the classifier exists.
- [ ] **Step 3: Implement the minimal component classifier and event-only scout**, recording only class counts, attempts, successful flips, and provenance.
- [ ] **Step 4: Run the classifier test and scout**, verifying the output contains no post-event displacement, escape, return, or intervention-outcome field.
- [ ] **Step 5: Commit and push** the scout milestone plus `PROGRESS.md`.

### Task 2: Frozen Stage A intervention runner

**Files:**
- Create: `experiments/T007_paired_effective_renewal/README.md`
- Create: `experiments/T007_paired_effective_renewal/config.json`
- Create: `experiments/T007_paired_effective_renewal/t007_intervention_runner.cpp`
- Modify: `experiments/T007_paired_effective_renewal/tests/test_t007_runner.py`

- [ ] **Step 1: Write failing regression tests** for exact same-variable consumption, equality of arms when selected update is a no-op, and branch-only divergence after a successful selected intervention.
- [ ] **Step 2: Run the tests**, confirming they fail because the runner has not been implemented.
- [ ] **Step 3: Implement the paired fork** after the selected update's edge and random draw have been consumed; copy bond state, all walkers, unwrapped coordinates, and RNG state; make the counterfactual selected update a no-op; then run both branches with independent copies of the same future RNG state.
- [ ] **Step 4: Run all regression tests** and verify they pass.
- [ ] **Step 5: Commit and push** the preregistration and tested production runner milestone before production outcomes.

### Task 3: Frozen production analysis

**Files:**
- Create: `experiments/T007_paired_effective_renewal/run_stage_a.py`
- Create: `experiments/T007_paired_effective_renewal/analyze_stage_a.py`
- Create: `experiments/T007_paired_effective_renewal/tests/test_t007_analysis.py`
- Create: `experiments/T007_paired_effective_renewal/REPORT.md`

- [ ] **Step 1: Write failing analysis tests** for run-ID grouping, topology-label shuffling, time-shuffled pair nulls, raw-attempt-rate null regression, and the frozen PASS/FAIL function.
- [ ] **Step 2: Run them** with `python3 -m unittest experiments/T007_paired_effective_renewal/tests -v`; they must fail before analysis exists.
- [ ] **Step 3: Implement and run only the frozen Stage A matrix**, retaining gain, loss, and neutral rows separately and recording checksums.
- [ ] **Step 4: Run the full test suite and analysis**, then classify the result using the preregistered rule.
- [ ] **Step 5: Update `PROGRESS.md`, commit intended source/docs/small processed summaries, push, and report whether the stopping rule permits Stage B.**
