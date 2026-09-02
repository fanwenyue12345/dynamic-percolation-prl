TASK: T010_cluster_episode_escape_transport

STATUS: RUNNING

LAST UPDATE: 2026-09-02 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — The authorized T010 scope and the closed T007/T008/T009 boundaries were reconstructed from the controller issue.
- M1 — Implemented an opt-in simulator-consistent frozen-component episode clock. Periodic toy tests cover bond opening, closing, immediate exit, delayed exit, re-entry, periodic-boundary membership, censoring, and off-by-one timing. The full D001/T010 simulator suite passes with episode mode disabled and enabled.

CURRENT MILESTONE: Run the permitted outcome-blind two-\(\tau\) scout and freeze the Phase-B protocol.

CURRENT NUMERICAL RESULT: No transport outcome has been calculated. The test suite has nine passing tests, including five episode-clock toy cases and output-format tests.

BLOCKERS: None.

NEXT STEP: Aggregate only episode count, completed-duration quantiles, censoring fraction, initial-cluster-size histogram, and wall-clock cost from the scout; use these to fix the horizon and sampling design.

GIT BRANCH: `agent/physics-research-codex/0a0b532f1984`

LATEST COMMIT: pending first T010 recorder milestone commit
