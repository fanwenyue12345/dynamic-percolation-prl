# T006 M200 two-timescale hold-out

TASK: Predict M200 `tau_bond=200` parity-return memory from frozen geometry and renewal memory.

STATUS: RUNNING

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Inspected the documented projected-dynamics / confined-exploration hypothesis and retained only a finite-horizon return-memory test.
- Frozen a static geometry input, additive-rate primary predictor, equal-parameter common-clock null, independent-run bootstrap, and binary PASS/FAIL rule before any static or held-out raw trajectories.
- Added test-first unit coverage for the primary and null predictor arithmetic.
- Preregistered recorder/analysis boundary committed and pushed before any T006 raw trajectory generation.
- Generated all 32 static/held-out raw runs, reduced them, applied the 2,000-draw independent-run bootstrap, and recorded a frozen FAIL.

CURRENT MILESTONE: Completed; evidence package awaiting independent review.

CURRENT NUMERICAL RESULT: The additive-rate closure fails: three static parity-return inputs are right-censored and the sole uncensored primary residual excludes zero.

BLOCKERS: None.

NEXT STEP: PRL Research Reviewer to assess the failed closure and select the next discriminating mechanism test or a human decision gate.

GIT BRANCH: agent/physics-research-codex/b8f3c0d0396d-1788322310

LATEST COMMIT: e911ad858b49199407d7c0cf1c1b3cc672b04570
