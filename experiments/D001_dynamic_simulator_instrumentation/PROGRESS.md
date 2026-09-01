# D001 progress

TASK: Instrument dynamic simulator for T002 Green--Kubo trajectories

STATUS: RUNNING

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- M0 source audited: original SHA256 verified and update/RNG conventions documented.
- M1 copied simulator builds: copied source builds with C++17 and the unmodified copy reproduces a small original EMSD output byte-for-byte.

CURRENT MILESTONE: M2 recorder implementation.

CURRENT NUMERICAL RESULT: Original-versus-unmodified-copy regression for `M=8`, `p=0.38`, `tau=10`, `gamma=1`, `run=1`, `max_time=32`, `N=16` has no output differences.

BLOCKERS: None.

NEXT STEP: Add opt-in compact velocity recording and a reader without perturbing RNG use.

GIT BRANCH: `agent/physics-research-codex/e748ce4d518c`

LATEST COMMIT: pending
