# D001 progress

TASK: Instrument dynamic PBC simulator for T002 trajectories

STATUS: COMPLETED

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — source simulator audited, including state-dependent selected-bond renewal.
- M1 — verbatim source copy built; original/copy legacy ensemble-MSD regression passed byte-for-byte at M=10, p=0.38, tau=100, gamma=1, run=1, max_time=20, N=20.
- M2 — opt-in fixed-buffer int8 trajectory recorder implemented; recording test passed.
- M3 — original/instrumented disabled-recording regression and enabled-recording legacy-output invariance passed byte-for-byte in the automated test.
- M4 — binary reader, shape/byte-count, velocity-domain, reconstruction, and run-ID/seed tests passed.
- M5 — explicit `--static` path verified: metadata records zero bond-update attempts while the normal walker update is retained.
- M6 — small M=200, p=0.38 pilot generated: two independent runs each for static, tau=100, tau=1000, and tau=10000; raw trajectories are ignored locally and checksummed in the committed manifest.
- M7 — final instrumentation validation report completed; no Green--Kubo interpretation performed.
- M8 — local immutable legacy reference baseline added; its SHA256 is now verified by the automated regression before compilation, eliminating the external Desktop-path dependency.
- M9 — full self-contained D001 regression rerun: all six tests passed, including reference SHA256, legacy-byte invariance with recording disabled and enabled, reader/writer, and exact-static controls.

CURRENT MILESTONE: Reviewed minor corrections completed; awaiting human scientific review.

CURRENT NUMERICAL RESULT: The six-test regression passed. The immutable reference SHA256 is `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`; pilot files remain unchanged at 2048 bytes = 64 steps × 16 walkers × 2 int8 components.

BLOCKERS: None for D001 instrumentation. T002 still requires a separately scoped statistical analysis plan.

NEXT STEP: Human scientific review, then decide whether to start T002 analysis using the validated recorder.

GIT BRANCH: `agent/physics-research-codex/1556af8c73e4`

LATEST COMMIT: current branch HEAD after the reviewed-corrections commit.
