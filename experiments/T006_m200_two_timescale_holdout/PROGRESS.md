# T006 M200 two-timescale hold-out

TASK: Predict M200 `tau_bond=200` parity-return memory from frozen geometry and renewal memory.

STATUS: RUNNING

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Inspected the documented projected-dynamics / confined-exploration hypothesis and retained only a finite-horizon return-memory test.
- Frozen a static geometry input, additive-rate primary predictor, equal-parameter common-clock null, independent-run bootstrap, and binary PASS/FAIL rule before any static or held-out raw trajectories.
- Added test-first unit coverage for the primary and null predictor arithmetic.
- Preregistered recorder/analysis boundary committed and pushed before any T006 raw trajectory generation.

CURRENT MILESTONE: Generate the frozen static and independently seeded held-out cohorts.

CURRENT NUMERICAL RESULT: None; no T006 static or `tau_bond=200` held-out trajectory has been generated.

BLOCKERS: None.

NEXT STEP: Generate the frozen static and independently seeded held-out cohorts, reduce, aggregate, and apply the frozen decision.

GIT BRANCH: agent/physics-research-codex/b8f3c0d0396d-1788322310

LATEST COMMIT: 3e5ee75
