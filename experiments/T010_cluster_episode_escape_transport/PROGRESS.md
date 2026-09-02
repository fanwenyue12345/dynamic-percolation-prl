TASK: T010_cluster_episode_escape_transport

STATUS: REVIEW

LAST UPDATE: 2026-09-02 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — The authorized T010 scope and the closed T007/T008/T009 boundaries were reconstructed from the controller issue.
- M1 — Implemented an opt-in simulator-consistent frozen-component episode clock. Periodic toy tests cover bond opening, closing, immediate exit, delayed exit, re-entry, periodic-boundary membership, censoring, and off-by-one timing. The full D001/T010 simulator suite passes with episode mode disabled and enabled.
- M2 — Completed the permitted outcome-blind scout at tau=1000 and 10000 with four independent run IDs per condition. Frozen the common horizon, sampling plan, censoring treatment, uncertainty unit, correlation regularization, direct-D window, and PASS/FAIL rule before production outcomes.
- M3 — Independent Phase-A review corrected the covariance bookkeeping: Bartlett pairs are now explicitly walker-local within a run, and a focused test rejects cross-walker and cross-run pairing. Committed whitespace and line endings were normalized.
- M4 — Ran the frozen Phase-B production design: 16 independent run IDs at each of tau=1000 and tau=10000, with M=200, p=0.38, gamma=1, H=100000, and eight selected walkers. The compiled simulator embeds source ID `5cc7f7446dc00531fe534d0f2d1024eabfab7cba`; its executable SHA-256 is `b244f795b086b18a54ddd7da17dae4a4ca4398cac48208bfedfeabaf5cb2b0cd`.
- M5 — Aggregated only the preregistered clustered escape statistics, full MSD decomposition, walker-local lag-32 Bartlett closure, and direct finite-horizon comparison. Both tau conditions satisfy the frozen PASS rule; the raw-file and source provenance are recorded in `production/analysis/provenance.json`.

CURRENT MILESTONE: Submit the bounded Phase-B result for independent review; no protocol revision or follow-on scan is authorized in this task.

CURRENT NUMERICAL RESULT: PASS at tau=1000 and tau=10000. The paired 95% bootstrap intervals for `D_episode-D_direct,H` are `[-0.002337, 0.000710]` and `[-0.000275, 0.000218]`. At both taus the decomposition residual is zero in exported precision and the terminal-censoring upper interval is below 0.05.

BLOCKERS: None.

NEXT STEP: Independent review of the fixed data/provenance and the bounded PASS decision.

GIT BRANCH: `agent/physics-research-codex/0a0b532f1984`

LATEST COMMIT: pending Phase-B analysis and documentation commit
