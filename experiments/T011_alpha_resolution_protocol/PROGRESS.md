TASK: T011_alpha_resolution_protocol

STATUS: RUNNING

LAST UPDATE: 2026-09-02 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — Reconstructed the independent-review boundary: T010 remains a finite-horizon closure only and its outcome-seen alpha values are excluded.
- M1 — Completed an outcome-blind two-condition wall-clock scout at `M=200`, `p=0.38`, `gamma=1`, `H=100000`, and 64 walkers with EMSD disabled. Only cost logs were saved.
- M2 — Frozen the new 32-run-per-condition direct-EMSD design, run-level curve aggregation, whole-curve bootstrap bands, max-T simultaneous uncertainty rule, and two-decrease/two-increase PASS criterion.
- M3 — Added the deterministic production-independent aggregator and synthetic regression coverage. The fixed RNG seed is `20260902`, percentiles use linear `(n-1)p` interpolation, and the tests cover complete-run-only resampling, grid/positivity rejection, and the all-16 max-T correction.
- M4 — Independent review opened the frozen production gate. Before generating any outcome, compiled the frozen `6b4c7e0` source, recorded its matching SHA-256, compiler/build command, executable SHA-256, and literal per-run production command.

CURRENT MILESTONE: Execute all frozen raw direct-EMSD runs at both renewal times; no run replacement or parameter change is permitted.

CURRENT NUMERICAL RESULT: No production MSD or alpha result exists for T011. The only scout numbers are wall times of 0.83 s (tau=1000) and 0.15 s (tau=10000); the new synthetic tests contain no physical data.

BLOCKERS: None.

NEXT STEP: Verify the complete raw-file manifest and apply the canonical aggregator unchanged.

GIT BRANCH: `agent/physics-research-codex/cdeb6a9b336c`

LATEST COMMIT: `d5f08fea7146bc247205d665a9ad22326e31966a` (pre-production base)
