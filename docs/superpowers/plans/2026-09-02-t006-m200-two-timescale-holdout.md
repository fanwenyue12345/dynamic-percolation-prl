# T006 M200 Two-Timescale Hold-Out Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Test a preregistered frozen-geometry plus renewal-memory prediction against an equal-parameter common-clock null on independently generated M200 `tau_bond=200` data.

**Architecture:** Reuse the immutable T005 dynamic recorder and reducer for the held-out cohort. Add an exact frozen-network wrapper for the static input, then aggregate static, T005 training, and hold-out records with run-ID bootstraps only.

**Tech Stack:** C++17 recorder/reducer, Python 3 standard library, `unittest`, Git.

---

### Task 1: Freeze estimator and input boundary

**Files:**
- Create: `experiments/T006_m200_two_timescale_holdout/{README.md,config.json,analyze_t006.py,tests/test_t006_analysis.py}`

- [ ] **Step 1: Write predictor tests before implementation.**

```python
prediction, coupling = two_timescale_prediction(100.0, 80.0, 40.0, 160.0)
assert round(prediction, 6) == 57.142857
assert round(coupling, 6) == 1.2
assert common_clock_prediction(40.0, 80.0, 160.0) == 80.0
```

- [ ] **Step 2: Run the test and require the missing-module failure.**

Run: `python3 -m unittest experiments/T006_m200_two_timescale_holdout/tests/test_t006_analysis.py -v`

Expected: import failure because `analyze_t006.py` does not exist.

- [ ] **Step 3: Implement the additive-rate and common-clock functions.**

```python
coupling = structural_time_train * (1.0 / return_time_train - 1.0 / static_time)
prediction = 1.0 / (1.0 / static_time + coupling / structural_time_holdout)
null_prediction = return_time_train * structural_time_holdout / structural_time_train
```

- [ ] **Step 4: Re-run the test and require all tests to pass.**

Run: `python3 -m unittest experiments/T006_m200_two_timescale_holdout/tests/test_t006_analysis.py -v`

Expected: 3 tests pass.

### Task 2: Freeze raw recorders and aggregation

**Files:**
- Create: `experiments/T006_m200_two_timescale_holdout/{t006_static_runner.cpp,run_holdout.py,aggregate_t006.py,.gitignore}`

- [ ] **Step 1: Keep T005 unchanged and implement the static wrapper.**

The wrapper includes `../T005_scale_audit/t005_probe_runner.cpp`, reuses its initial lattice and walker rules, and omits calls to `renew`.  It records static-mode metadata and refuses an existing output directory.

- [ ] **Step 2: Aggregate independent run-ID bootstrap draws.**

For every bootstrap draw, resample static, T005 training, and held-out cohorts independently; calculate both predictions and residuals.  Preserve a draw only when all required decay times are uncensored and the primary coupling is positive.

- [ ] **Step 3: Apply the frozen binary decision.**

Accept only when four primary residual intervals contain zero and the primary model beats the null in at least three metrics, with a win at each density.  Otherwise record `FAIL` without refitting.

### Task 3: Reproduce and report

**Files:**
- Create: `experiments/T006_m200_two_timescale_holdout/{data/processed, tables, REPORT.md}`
- Modify: `experiments/T006_m200_two_timescale_holdout/PROGRESS.md`

- [ ] **Step 1: Commit and push Tasks 1–2 before any raw trajectory.**

Run: `git add docs/superpowers/plans/2026-09-02-t006-m200-two-timescale-holdout.md experiments/T006_m200_two_timescale_holdout && git commit -m "feat: preregister T006 M200 hold-out" && git push -u origin HEAD`

Expected: a remote commit pins the test, estimator, recorders, configuration, and decision rule before generation.

- [ ] **Step 2: Run the full frozen workflow.**

Run: `python3 experiments/T006_m200_two_timescale_holdout/run_holdout.py`

Expected: eight raw runs per static and held-out density, four reduced tables, 2,000-draw bootstrap outputs, and one printed PASS/FAIL outcome.

- [ ] **Step 3: Run tests and inspect the generated decision tables.**

Run: `python3 -m unittest experiments/T006_m200_two_timescale_holdout/tests/test_t006_analysis.py -v`

Expected: all tests pass; `tables/prediction_summary.csv` and `tables/preregistered_outcome.json` match the terminal decision.

- [ ] **Step 4: Commit, push, and report scope limits.**

Run: `git add experiments/T006_m200_two_timescale_holdout && git commit -m "data: complete T006 M200 hold-out" && git push`

Expected: versioned report, reduced outputs, provenance, and PROGRESS update; ignored raw records remain identifiable only by provenance hashes.
