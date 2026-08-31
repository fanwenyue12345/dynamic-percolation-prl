# Static Cluster Spectral Validation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a self-contained, exact numerical validation of the fixed finite-cluster spectral MSD, step-correlation, Green--Kubo, parity, and Abel-cancellation identities specified in `docs/validation/static_cluster_spectral_validation_codex.md`.

**Architecture:** All new code and data live under `experiments/T001_static_cluster_spectral_validation/`. A small graph/geometry module constructs and unwraps PBC clusters; an independent exact/spectral module evaluates every identity; a single driver enforces the canonical → random non-wrapping → Monte Carlo gate and writes all tables, plots, and the required report.

**Tech Stack:** Python 3.9, NumPy, Matplotlib, pytest, CSV/JSON/Markdown.

---

### Task 1: Establish an isolated reproducible Python environment and task layout

**Files:**
- Create: `experiments/T001_static_cluster_spectral_validation/README.md`
- Create: `experiments/T001_static_cluster_spectral_validation/requirements.txt`
- Create: `experiments/T001_static_cluster_spectral_validation/{src,tests,scripts,outputs/figures,outputs/tables,outputs/logs}`

- [ ] Create the directory tree and pin only `numpy`, `matplotlib`, and `pytest` in `requirements.txt`.
- [ ] Record the scientific scope and explicit exclusions in the README.
- [ ] Create `.venv` locally (excluded from version control) and install the requirements.
- [ ] Verify imports with `.venv/bin/python -c 'import numpy, matplotlib, pytest'`.

### Task 2: Test and implement PBC-safe finite cluster geometry

**Files:**
- Create: `.../tests/test_unwrap.py`
- Create: `.../src/cluster_graph.py`

- [ ] Write failing tests for a dimer crossing `x=0/M-1`, asserting unit unwrapped bond lengths and `is_wrapping=False`; and for a path closing around an `M`-periodic direction, asserting `is_wrapping=True`.
- [ ] Run `pytest tests/test_unwrap.py -q` and confirm the expected missing-module failure.
- [ ] Implement BFS unwrapping from the root coordinate, recording winding mismatches as integer multiples of `M`; reject wrapping clusters from finite-cluster validation.
- [ ] Re-run `pytest tests/test_unwrap.py -q` and require all tests pass.

### Task 3: Test and implement transition and spectral objects

**Files:**
- Create: `.../tests/test_canonical_clusters.py`
- Create: `.../src/spectral_analysis.py`

- [ ] Write failing dimer, line, square-cycle, and T-cluster tests for degree-normalized `P`, `pi`, detailed balance, normalized-Laplacian spectrum, `pi`-orthonormal modes, and preservation of `nu=-1`.
- [ ] Run the canonical test module and confirm a test failure before implementation.
- [ ] Implement `compute_static_modes(cluster)` with the symmetric `numpy.linalg.eigh` solver and `phi=u/sqrt(pi)`.
- [ ] Verify exact dimer eigenvalues `{1,-1}`, 3-line `pi=(1/4,1/2,1/4)`, and square degeneracy.

### Task 4: Test and implement mode weights and exact three-way MSD comparison

**Files:**
- Create: `.../tests/test_green_kubo.py`
- Create: `.../src/static_observables.py`

- [ ] Write failing tests for Parseval weights, exact direct matrix-power MSD, spectral MSD, and adjacent-time parity averaging on all canonical clusters.
- [ ] Run the tests and confirm the intended feature-level failure.
- [ ] Implement `compute_mode_weights(cluster)`, `compute_static_msd_spectrum(cluster, times)`, and independent direct matrix-power MSD using unwrapped coordinates.
- [ ] Require direct-versus-spectral and parity-average identities below the specification tolerances.

### Task 5: Test and implement correlation, Green--Kubo, slopes, and Abel regularization

**Files:**
- Modify: `.../tests/test_green_kubo.py`
- Modify: `.../src/static_observables.py`

- [ ] Write failing tests for `C(0)=1`, MSD second-difference versus spectral correlation, Green--Kubo MSD reconstruction, slope/cumulative-correlation/spectral-slope equality, and the dimer Abel limit.
- [ ] Run the selected tests and confirm they fail for missing behavior.
- [ ] Implement `compute_step_correlation_spectrum(cluster, lags)`, `reconstruct_msd_from_correlation(C, times)`, parity plateau checks, and the closed-form Abel sum.
- [ ] Re-run all canonical tests and stop if any exact identity fails.

### Task 6: Add random non-wrapping percolation batch validation

**Files:**
- Create: `.../tests/test_random_clusters.py`
- Create: `.../src/random_clusters.py`
- Create: `.../scripts/run_full_validation.py`

- [ ] Write a failing deterministic-generation test requiring fixed seed, PBC wrapping detection, singleton counting, and a finite 2–200-site candidate.
- [ ] Run it and confirm it fails before implementation.
- [ ] Implement independent PBC bond sampling, component extraction, and the batch evaluator at `M={16,24,32}`, `p={0.30,0.38,0.44}` until at least 100 finite non-wrapping clusters are assessed.
- [ ] Emit the required CSV columns and retain JSON counterexample payloads for every failing cluster.
- [ ] Run all exact/spectral tests and only proceed when the batch gate has zero failures.

### Task 7: Run Monte Carlo as an independent third check

**Files:**
- Create: `.../src/monte_carlo.py`
- Create: `.../outputs/tables/monte_carlo_validation.csv`

- [ ] Write a failing stationary-start MC result-schema test.
- [ ] Run it and confirm the intended failure.
- [ ] Implement trajectories sampled from `pi`, using direct walker transitions without matrix powers for a dimer, canonical irregular clusters, and 5–10 selected random clusters.
- [ ] Enforce `abs(MC_mean-exact_value) <= 4*MC_SE` at every evaluated point and record z scores.

### Task 8: Generate figures, report, and final verification

**Files:**
- Create: `.../src/plot_validation.py`
- Create: `.../outputs/figures/V1_parity.*` through `V6_batch_errors.*`
- Create: `.../outputs/validation_report.md`

- [ ] Generate V1–V6 from saved numerical tables with the project plot guide: no grids, serif/STIX text, full readable labels, and both PNG and PDF exports.
- [ ] Include a compact figure contract (question, data, formula, axes, interpretation, limitations) in the README/report for each plot.
- [ ] Include environment, canonical outcomes, random counts, all maximum errors, full failure payload locations, and direct YES answers to Q1–Q5 in the report.
- [ ] End the report verbatim with the required PASS or FAIL line.
- [ ] Freshly execute `.venv/bin/python scripts/run_full_validation.py`, `.venv/bin/pytest -q`, inspect every PNG at rendered size, and compare every requirement in the authoritative specification against emitted outputs before reporting results.
