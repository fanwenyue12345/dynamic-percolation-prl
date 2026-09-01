# D001 progress

TASK: Instrument dynamic simulator for T002 Green--Kubo trajectories

STATUS: RUNNING

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- M0 source audited: original SHA256 verified and update/RNG conventions documented.
- M1 copied simulator builds: copied source builds with C++17 and the unmodified copy reproduces a small original EMSD output byte-for-byte.
- M2 recorder implemented: opt-in int8 `(dx,dy)` writer, metadata, and Green--Kubo-ready reader added without RNG calls.
- M3 regression PASS: with recording disabled, the instrumented executable matches original small-run scientific output byte-for-byte.
- M4 reader/writer tests PASS: binary round-trip, reconstruction, allowed step set, metadata agreement, run identity, and static-path checks pass.

CURRENT MILESTONE: M5 exact-static verification and M6 small pilot generation.

CURRENT NUMERICAL RESULT: Six automated tests pass. The source regression remains byte-identical for `M=8`, `p=0.38`, `tau=10`, `gamma=1`, `run=1`, `max_time=32`, `N=16` with recording disabled.

BLOCKERS: None.

NEXT STEP: Run exact-static control and the specified four-condition M=200 pilot.

GIT BRANCH: `agent/physics-research-codex/e748ce4d518c`

LATEST COMMIT: pending
