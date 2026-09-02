TASK: T010_cluster_episode_escape_transport

STATUS: RUNNING

LAST UPDATE: 2026-09-02 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — The authorized T010 scope and the closed T007/T008/T009 boundaries were reconstructed from the controller issue.
- M1 — Implemented an opt-in simulator-consistent frozen-component episode clock. Periodic toy tests cover bond opening, closing, immediate exit, delayed exit, re-entry, periodic-boundary membership, censoring, and off-by-one timing. The full D001/T010 simulator suite passes with episode mode disabled and enabled.
- M2 — Completed the permitted outcome-blind scout at tau=1000 and 10000 with four independent run IDs per condition. Frozen the common horizon, sampling plan, censoring treatment, uncertainty unit, correlation regularization, direct-D window, and PASS/FAIL rule before production outcomes.
- M3 — Independent Phase-A review corrected the covariance bookkeeping: Bartlett pairs are now explicitly walker-local within a run, and a focused test rejects cross-walker and cross-run pairing. Committed whitespace and line endings were normalized.
- M4 — Ran the frozen Phase-B production design: 16 independent run IDs at each of tau=1000 and tau=10000, with M=200, p=0.38, gamma=1, H=100000, and eight selected walkers. The compiled simulator embeds source ID `5cc7f7446dc00531fe534d0f2d1024eabfab7cba`; its executable SHA-256 is `b244f795b086b18a54ddd7da17dae4a4ca4398cac48208bfedfeabaf5cb2b0cd`.

CURRENT MILESTONE: Aggregate the frozen Phase-B records only with the preregistered estimators and decision rules.

CURRENT NUMERICAL RESULT: Production data are complete but not yet aggregated or interpreted. Each tau has 16 episode files, 16 age files, and 16 direct-EMSD files. The pre-production test suite has nine simulator tests and three T010 aggregation/correlation tests passing.

BLOCKERS: None.

NEXT STEP: Compute the preregistered clustered escape statistics, MSD decomposition, Bartlett-corrected closure, direct comparison, and PASS/NO-GO decision.

GIT BRANCH: `agent/physics-research-codex/0a0b532f1984`

LATEST COMMIT: `5cc7f7446dc00531fe534d0f2d1024eabfab7cba` (production outputs uncommitted)
