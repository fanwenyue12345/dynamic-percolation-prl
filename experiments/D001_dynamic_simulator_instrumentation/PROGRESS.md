# D001 progress

TASK: Instrument dynamic PBC simulator for T002 trajectories

STATUS: RUNNING

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — source simulator audited, including state-dependent selected-bond renewal.
- M1 — verbatim source copy built; original/copy legacy ensemble-MSD regression passed byte-for-byte at M=10, p=0.38, tau=100, gamma=1, run=1, max_time=20, N=20.
- M2 — opt-in fixed-buffer int8 trajectory recorder implemented; recording test passed.
- M3 — original/instrumented disabled-recording regression and enabled-recording legacy-output invariance passed byte-for-byte in the automated test.
- M4 — binary reader, shape/byte-count, velocity-domain, reconstruction, and run-ID/seed tests passed.
- M5 — explicit `--static` path verified: metadata records zero bond-update attempts while the normal walker update is retained.

CURRENT MILESTONE: M6 — generate the small M=200, p=0.38 technical pilot and manifests.

CURRENT NUMERICAL RESULT: Four integration tests pass. Disabled recording and enabled recording both preserve the original legacy output byte-for-byte in the M=10 test; static metadata reports `bond_update_attempts=0`.

BLOCKERS: None.

NEXT STEP: Run a deliberately short M=200 pilot for static, tau=100, tau=1000, and tau=10000; keep raw binary files untracked and commit only manifests and summaries.

GIT BRANCH: `agent/physics-research-codex/e3de206c4ab4`

LATEST COMMIT: Pending M2--M5 validation commit.
