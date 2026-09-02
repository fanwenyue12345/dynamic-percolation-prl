TASK: T010_cluster_episode_escape_transport

STATUS: REVIEW

LAST UPDATE: 2026-09-02 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — The authorized T010 scope and the closed T007/T008/T009 boundaries were reconstructed from the controller issue.
- M1 — Implemented an opt-in simulator-consistent frozen-component episode clock. Periodic toy tests cover bond opening, closing, immediate exit, delayed exit, re-entry, periodic-boundary membership, censoring, and off-by-one timing. The full D001/T010 simulator suite passes with episode mode disabled and enabled.
- M2 — Completed the permitted outcome-blind scout at tau=1000 and 10000 with four independent run IDs per condition. Frozen the common horizon, sampling plan, censoring treatment, uncertainty unit, correlation regularization, direct-D window, and PASS/FAIL rule before production outcomes.
- M3 — Independent Phase-A review corrected the covariance bookkeeping: Bartlett pairs are now explicitly walker-local within a run, and a focused test rejects cross-walker and cross-run pairing. Committed whitespace and line endings were normalized.

CURRENT MILESTONE: Return the corrected frozen protocol for reviewer confirmation; production is explicitly not started.

CURRENT NUMERICAL RESULT: Blind scout only: mean censoring is 0.00271 (tau=1000) and 0.01578 (tau=10000). No transport outcome has been calculated. The test suite has nine passing tests, including five episode-clock toy cases and output-format tests.

BLOCKERS: None.

NEXT STEP: Reviewer audits the time indexing, censoring, run-level uncertainty plan, and diffusion closure before any Phase-B production command.

GIT BRANCH: `agent/physics-research-codex/0a0b532f1984`

LATEST COMMIT: pending covariance-bookkeeping correction commit
