# T014 Original Alpha Validation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute an estimator-faithful, frozen-interval T011 run-ID bootstrap validation without modifying T013 or generating trajectories.

**Architecture:** The analysis imports and calls the historical `local_log_slope` function directly after verifying its SHA-256.  A small deterministic analysis module loads only the sealed T011 files, resamples complete runs, and writes auditable tables and a descriptive figure.

**Tech Stack:** Python 3.9, NumPy, Matplotlib, `unittest`, Git SHA-256 sealing.

---

### Task 1: Freeze the analysis boundary

**Files:**
- Create: `experiments/T014_original_alpha_valley_validation/FROZEN_PACKET.json`
- Create: `experiments/T014_original_alpha_valley_validation/PREREGISTRATION.md`
- Create: `experiments/T014_original_alpha_valley_validation/PROGRESS.md`

- [ ] **Step 1: Commit the sealed estimator, discovery hashes, T011 identity, intervals, seed, and decision rule before accessing any T011 numerical curve.**

Run: `git add experiments/T014_original_alpha_valley_validation && git commit -m "docs: freeze T014 original-alpha packet"`

Expected: a committed packet whose T011 paths have not been numerically read by this task.

### Task 2: Prove estimator fidelity

**Files:**
- Create: `experiments/T014_original_alpha_valley_validation/tests/test_original_alpha_validation.py`
- Create: `experiments/T014_original_alpha_valley_validation/scripts/confirm_original_alpha.py`

- [ ] **Step 1: Write a failing synthetic test that imports the historical function and requires the confirmation entry point to return the same time grid and alpha array bit-for-bit for one fixed positive MSD curve.**

```python
times, alpha = estimate_alpha(time, msd)
np.testing.assert_array_equal(times, legacy_time)
np.testing.assert_array_equal(alpha, legacy_alpha)
```

- [ ] **Step 2: Run the synthetic test before implementation.**

Run: `python -m unittest experiments/T014_original_alpha_valley_validation/tests/test_original_alpha_validation.py -v`

Expected: FAIL because the confirmation entry point does not exist.

- [ ] **Step 3: Implement the smallest direct-call adapter and a SHA verification that rejects a changed historical estimator.**

- [ ] **Step 4: Re-run the synthetic suite.**

Run: `python -m unittest experiments/T014_original_alpha_valley_validation/tests/test_original_alpha_validation.py -v`

Expected: PASS.

### Task 3: Execute frozen confirmation and report

**Files:**
- Create: `experiments/T014_original_alpha_valley_validation/production/analysis/summary.json`
- Create: `experiments/T014_original_alpha_valley_validation/production/analysis/bootstrap_contrasts.csv`
- Create: `experiments/T014_original_alpha_valley_validation/production/analysis/alpha_curves.csv`
- Create: `experiments/T014_original_alpha_valley_validation/production/figures/original_alpha_bootstrap.png`

- [ ] **Step 1: Run the confirmation once, loading exactly the T011 runs in the sealed packet.**

Run: `python experiments/T014_original_alpha_valley_validation/scripts/confirm_original_alpha.py experiments/T014_original_alpha_valley_validation`

Expected: only fixed outputs, including both simultaneous lower bounds per tau and an overall decision.

- [ ] **Step 2: Run the complete synthetic and production-integrity suites, inspect the PNG, update the reproducibility report and progress file, commit, and push.**

Run: `python -m unittest experiments/T014_original_alpha_valley_validation/tests/test_original_alpha_validation.py -v`

Expected: PASS with a report that makes no mechanism claim.
