# T005 bounded fixed-probe scale audit

TASK: Compare M=100 and M=200 at tau_bond=100 for p=0.38 and p=0.50.

STATUS: COMPLETED

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Fixed scientific scope, conditions, burn-in rationale, censoring, and scale decision rule before trajectory generation.
- Frozen and pushed the tested recorder/reducer/configuration boundary before trajectories.
- Generated the overwrite-protected M100_p038 run-01 smoke record; metadata and expected 200,000-byte probe / 256,000-byte velocity streams validated.
- Generated all 32 independent raw records, reduced all four conditions, and aggregated full structural/even/odd curves with run-ID uncertainty.
- Applied the frozen decision rule: both p=0.38 and p=0.50 are size-disagreeing; subsequent scientific tests must use M=200.

CURRENT MILESTONE: Completed; evidence package awaiting independent review.

CURRENT NUMERICAL RESULT: Threshold times are mutually compatible across size, but p=0.38 structural and p=0.50 odd-return complete-curve overlap fractions fall below the preregistered 0.90 threshold.

BLOCKERS: None.

NEXT STEP: PRL Research Reviewer to assess the M=200-only branch and the non-predictor scope.

GIT BRANCH: agent/physics-research-codex/79225742b487

LATEST COMMIT: 789f063 (completed T005 outputs)
