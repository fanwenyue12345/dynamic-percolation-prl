# T018 Candidate Transfer Falsification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Falsify one preregistered, normalized single-rate frozen-kernel damping transfer using T002 processed curves only, fitting `tau=100` and holding out `tau=10`.

**Architecture:** A frozen JSON specification is created before any curve values are read.  One Python analysis script validates the 24 immutable CSV inputs, fits only the dimensionless rate `lambda` against the mean `tau=100` correlation over lags 1--256, and carries this rate to `tau=10` by the fixed `100/tau` scaling.  Bootstrap replicates resample run IDs independently within static, calibration, and held-out conditions.

**Tech Stack:** Python 3 standard library, NumPy, Matplotlib, CSV/JSON, unittest.

---

### Task 1: Freeze the scientific specification and progress record

**Files:**
- Create: `experiments/T018_candidate_transfer_falsification/FROZEN_SPEC.json`
- Create: `experiments/T018_candidate_transfer_falsification/README.md`
- Create: `experiments/T018_candidate_transfer_falsification/PROGRESS.md`

- [ ] **Step 1: Create a pre-outcome specification**

Record the sealed T002 source commit `74fdd30e299937af266ab5b19bc3e93e24f33bc7`, the formula
`C_pred(0;tau)=C_dyn,obs(0;tau)` and
`C_pred(k;tau)=exp[-lambda*(100/tau)*k/100] C_fr(k)` for `1 <= k <= 256`.
Fix calibration to unweighted least squares over `k=1..256` at `tau=100`, bootstrap count 10,000, and primary uncertainty unit as independent run ID.

- [ ] **Step 2: Define the criterion before outcomes**

Set `PASS` only if the held-out `tau=10` mean-curve `R2 >= 0.50`, the held-out `Delta S(256)` signs agree, and its predicted/observed magnitude ratio lies in `[0.5, 2.0]`.  Otherwise set `FAIL`; no alternative form or added parameter may be evaluated.

- [ ] **Step 3: Commit the preregistration milestone**

Run: `git add experiments/T018_candidate_transfer_falsification docs/superpowers/plans/2026-09-03-t018-candidate-transfer-falsification.md && git commit -m "docs: preregister T018 candidate transfer test"`

Expected: a commit contains only pre-outcome specification, plan, and progress documentation.

### Task 2: Add test-first validation for the transfer calculation

**Files:**
- Create: `experiments/T018_candidate_transfer_falsification/tests/test_candidate_transfer.py`
- Create: `experiments/T018_candidate_transfer_falsification/scripts/analyze_candidate_transfer.py`

- [ ] **Step 1: Write the failing unit tests**

Write tests importing a not-yet-existing `predict_correlation`, `cumulative_sum`, and `fit_lambda`; assert `predict_correlation` preserves the boundary at lag zero and follows the specified exponential damping thereafter, `cumulative_sum` obeys `S(T)-S(T-1)=2C(T)`, and noiseless synthetic calibration recovers `lambda=0.5`.

- [ ] **Step 2: Run the tests to verify RED**

Run: `python3 -m unittest experiments/T018_candidate_transfer_falsification/tests/test_candidate_transfer.py -v`

Expected: FAIL because `analyze_candidate_transfer.py` does not exist.

- [ ] **Step 3: Implement the minimal reusable functions**

Implement only the three tested numerical functions, using 60 deterministic golden-section iterations on the predeclared bounded interval `0 <= lambda <= 20`.

- [ ] **Step 4: Run tests to verify GREEN**

Run: `python3 -m unittest experiments/T018_candidate_transfer_falsification/tests/test_candidate_transfer.py -v`

Expected: PASS with three tests.

### Task 3: Execute immutable-input analysis and generate audited outputs

**Files:**
- Modify: `experiments/T018_candidate_transfer_falsification/scripts/analyze_candidate_transfer.py`
- Create: `experiments/T018_candidate_transfer_falsification/tables/input_validation.csv`
- Create: `experiments/T018_candidate_transfer_falsification/tables/calibration_tau100.csv`
- Create: `experiments/T018_candidate_transfer_falsification/tables/heldout_tau10_summary.csv`
- Create: `experiments/T018_candidate_transfer_falsification/tables/heldout_tau10_curve.csv`
- Create: `experiments/T018_candidate_transfer_falsification/PROVENANCE.json`
- Create: `experiments/T018_candidate_transfer_falsification/REPORT.md`
- Create: `experiments/T018_candidate_transfer_falsification/figures/heldout_transfer.png`

- [ ] **Step 1: Validate all source curve identity before deriving values**

Check the exact header, all 24 expected filenames, lags 0--256, and SHA-256 values recorded in T002 provenance.  Emit an audit table and fail closed on any mismatch.

- [ ] **Step 2: Run the fixed calibration and held-out bootstrap**

For each bootstrap replicate, sample eight run IDs independently per condition; fit `lambda` from sampled static and `tau=100`, use it unchanged with rate multiplier ten at `tau=10`, retain observed `C_dyn(0)` only at `k=0`, and calculate full-curve residuals and `S(256)`.

- [ ] **Step 3: Generate an interpretable held-out figure**

Plot the held-out observed and candidate `C(k)` with bootstrap bands and the observed/candidate finite `S(T)` through 256.  Label provenance, formula, boundary condition, finite horizon, and that it is a failed/pass candidate evaluation rather than a transport prediction.

- [ ] **Step 4: Run final verification**

Run: `python3 experiments/T018_candidate_transfer_falsification/scripts/analyze_candidate_transfer.py && python3 -m unittest experiments/T018_candidate_transfer_falsification/tests/test_candidate_transfer.py -v`

Expected: all validation checks and all unit tests pass; report records the predeclared PASS/FAIL outcome.

### Task 4: Record completion and publish the packet

**Files:**
- Modify: `experiments/T018_candidate_transfer_falsification/PROGRESS.md`

- [ ] **Step 1: Inspect generated PNG at display size**

Run the image inspection tool and check that labels, uncertainty bands, and finite-horizon annotation are legible and non-overlapping.

- [ ] **Step 2: Commit and push the reproducible result**

Run: `git add experiments/T018_candidate_transfer_falsification && git commit -m "analysis: falsify preregistered T018 transfer candidate" && git push -u origin HEAD`

Expected: branch is pushed with result tables, code, tests, figure, report, provenance, and completed progress record.
