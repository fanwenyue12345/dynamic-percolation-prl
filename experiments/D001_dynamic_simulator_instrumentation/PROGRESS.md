# D001 progress

TASK: Instrument dynamic simulator for T002 Green--Kubo trajectories

STATUS: RUNNING

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- M0 source audited: original SHA256 verified and update/RNG conventions documented.
- M1 copied simulator builds: copied source builds with C++17 and the unmodified copy reproduces a small original EMSD output byte-for-byte.
- M2 recorder implemented: opt-in int8 `(dx,dy)` writer, metadata, and Green--Kubo-ready reader added without RNG calls.

CURRENT MILESTONE: M3 regression and M4 reader/writer validation.

CURRENT NUMERICAL RESULT: Original-versus-unmodified-copy regression for `M=8`, `p=0.38`, `tau=10`, `gamma=1`, `run=1`, `max_time=32`, `N=16` has no output differences.

BLOCKERS: None.

NEXT STEP: Re-run regression after instrumentation, then generate only the specified small pilot.

GIT BRANCH: `agent/physics-research-codex/e748ce4d518c`

LATEST COMMIT: pending
