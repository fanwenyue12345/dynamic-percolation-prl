# D001 progress

TASK: Instrument dynamic simulator for T002 Green--Kubo trajectories

STATUS: COMPLETED

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- M0 source audited: original SHA256 verified and update/RNG conventions documented.
- M1 copied simulator builds: copied source builds with C++17 and the unmodified copy reproduces a small original EMSD output byte-for-byte.
- M2 recorder implemented: opt-in int8 `(dx,dy)` writer, metadata, and Green--Kubo-ready reader added without RNG calls.
- M3 regression PASS: with recording disabled, the instrumented executable matches original small-run scientific output byte-for-byte.
- M4 reader/writer tests PASS: binary round-trip, reconstruction, allowed step set, metadata agreement, run identity, and static-path checks pass.
- M5 exact static verified: `tau <= 0` takes the no-renewal path; two nonpositive values with the same explicit seed yield identical recorded velocities.
- M6 small M=200, p=0.38 pilot generated: exact static plus `tau_bond=100`, `1000`, and `10000`, each with 4096 contiguous steps for four walkers.
- M7 final report completed.

CURRENT MILESTONE: Complete; awaiting scientific review before T002 analysis.

CURRENT NUMERICAL RESULT: Six automated tests pass. Four pilot binaries have shape `(4096, 4, 2)` and size 32768 bytes each; static metadata reports zero bond-update calls, dynamic metadata reports 4096.

BLOCKERS: None.

NEXT STEP: T002 may use these trajectories for correlation analysis after scientific review; D001 itself performs no Green--Kubo analysis.

GIT BRANCH: `agent/physics-research-codex/e748ce4d518c`

LATEST COMMIT: pending
