# T005 bounded fixed-probe scale audit

TASK: Compare M=100 and M=200 at tau_bond=100 for p=0.38 and p=0.50.

STATUS: RUNNING

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Fixed scientific scope, conditions, burn-in rationale, censoring, and scale decision rule before trajectory generation.
- Frozen and pushed the tested recorder/reducer/configuration boundary before trajectories.
- Generated the overwrite-protected M100_p038 run-01 smoke record; metadata and expected 200,000-byte probe / 256,000-byte velocity streams validated.

CURRENT MILESTONE: Generate the remaining independent raw records and reduce all four conditions.

CURRENT NUMERICAL RESULT: Smoke record only; no condition or scale result claimed.

BLOCKERS: None.

NEXT STEP: Complete the remaining 31 raw records without overwrite, reduce at max_lag=1000, and aggregate run-ID uncertainty.

GIT BRANCH: agent/physics-research-codex/79225742b487

LATEST COMMIT: aa24d47 (frozen T005 protocol)
