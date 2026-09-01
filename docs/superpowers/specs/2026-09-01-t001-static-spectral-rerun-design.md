# T001 static spectral validation rerun — design

## Purpose

Reproduce the already implemented T001 fixed-static-cluster spectral validation
in the current environment.  This is a rerun, not a code review, refactor, or
new physical-model study.

## Scope and invariants

- Work only in `experiments/T001_static_cluster_spectral_validation` outputs.
- Preserve the degree-normalized random walk, normalized-Laplacian spectrum,
  retained negative modes, and BFS-unwrapped non-wrapping PBC coordinates.
- Preserve the existing fixed seed (`20260831`), random-batch parameters,
  exact-time range, and Monte Carlo configuration.
- Do not modify the dynamic-renewal analysis, manuscript, raw data, or the
  static-validation implementation unless execution exposes an actual failure.

## Execution and data flow

Run `scripts/run_full_validation.py` from the T001 task directory.  The runner
constructs canonical clusters and 135 eligible random finite percolation
clusters, performs exact matrix/spectral/Green--Kubo validations, writes the
tables and figures V1--V6, then carries out 510 stationary-start Monte Carlo
comparison points.  It writes the authoritative result to
`outputs/validation_report.md`.

## Acceptance and failure behavior

The rerun passes only if all exact identities meet their existing tolerances,
all Monte Carlo points satisfy the existing four-standard-error criterion, and
the full pytest suite passes.  On an exact failure, the runner returns a
non-zero status and saves counterexample payloads under
`outputs/counterexamples/`; the failure will be reported without silently
changing parameters or model conventions.

## Deliverables

Updated T001 tables, V1--V6 PNG/PDF figures, validation report, and a concise
completion summary with the commands and observed pass/fail results.
