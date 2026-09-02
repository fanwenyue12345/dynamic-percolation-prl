# T009 Renewal-Tempered Static-Spectrum Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans or superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Test the one-amplitude renewal-tempered static-spectrum prediction only if the predeclared calibration and holdout inputs are available with auditable provenance.

**Architecture:** The experiment reads a frozen static spectral measure and velocity/MSD observations for the calibration condition `p=0.50, tau=100` and the holdout `p=0.50, tau=200`. It fixes the amplitude from calibration velocity correlations only, reconstructs correlation, MSD, alpha, and long-time diffusion by the exact discrete Green--Kubo identities, and compares the held-out prediction to a scalar exponential-filter null using the same amplitude. A preflight gate rejects missing, aggregate-only, or unprovenanced input rather than substituting data or inferring a holdout filter.

**Tech Stack:** Python 3 standard library, JSON/CSV, `unittest`.

---

### Task 1: Freeze protocol and input contract

**Files:**
- Create: `experiments/T009_renewal_tempered_static_spectrum/config.json`
- Create: `experiments/T009_renewal_tempered_static_spectrum/PREREGISTRATION.md`

- [ ] Specify `x=d_piv/d_w=(3/4)/2.878`, the sole fitted amplitude, calibration/holdout split, exact score fields, scalar-null definition, and fail rule.
- [ ] Specify the required static spectrum and run-resolved correlation/MSD input schemas plus SHA-256 provenance requirements.
- [ ] Commit the frozen protocol before a holdout file is read by a comparison routine.

### Task 2: Test exact reconstructions and the availability gate

**Files:**
- Create: `experiments/T009_renewal_tempered_static_spectrum/tests/test_t009_theory.py`
- Create: `experiments/T009_renewal_tempered_static_spectrum/analyze_t009.py`

- [ ] Write failing unit tests that require the zero-amplitude frozen limit, exact finite discrete Green--Kubo reconstruction, no-label scalar null, and rejection of unavailable holdout inputs.
- [ ] Run the tests to verify the missing implementation fails.
- [ ] Implement only the frozen formula and input preflight necessary to pass those tests.
- [ ] Run the tests again and confirm all pass.

### Task 3: Derive and document the theory

**Files:**
- Create: `experiments/T009_renewal_tempered_static_spectrum/THEORY.md`
- Create: `experiments/T009_renewal_tempered_static_spectrum/README.md`

- [ ] Give the discrete Markov-mode representation, its renewal survival factor, exact correlation, MSD, finite-time diffusion, alpha, and infinite-time Green--Kubo formulas.
- [ ] State why the scalar exponential null uses the same calibrated amplitude and why neither model has an additive diffusion term.

### Task 4: Run only the preflight/reanalysis permitted by available inputs

**Files:**
- Create: `experiments/T009_renewal_tempered_static_spectrum/data/processed/input_availability.json`
- Create: `experiments/T009_renewal_tempered_static_spectrum/REPORT.md`
- Modify: `experiments/T009_renewal_tempered_static_spectrum/PROGRESS.md`

- [ ] Run the availability checker without generating trajectories or reading a holdout comparison when any required input is absent.
- [ ] Classify the result as PASS, FAIL, or INELIGIBLE according to the frozen preflight gate; do not convert unavailable data into a scientific holdout FAIL.
- [ ] Commit the report and provenance output.
