# D001 progress

TASK: Instrument dynamic PBC simulator for T002 trajectories

STATUS: RUNNING

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — source simulator audited, including state-dependent selected-bond renewal.
- M1 — verbatim source copy built; original/copy legacy ensemble-MSD regression passed byte-for-byte at M=10, p=0.38, tau=100, gamma=1, run=1, max_time=20, N=20.

CURRENT MILESTONE: M2 — write failing recorder tests, then implement opt-in recording.

CURRENT NUMERICAL RESULT: Original and verbatim-copy legacy output directory diff is empty on the small deterministic regression; source and copy SHA256 are both `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`.

BLOCKERS: None.

NEXT STEP: Create automated tests that fail against the verbatim copy because the trajectory options do not yet exist.

GIT BRANCH: `agent/physics-research-codex/e3de206c4ab4`

LATEST COMMIT: Pending M1 commit.
