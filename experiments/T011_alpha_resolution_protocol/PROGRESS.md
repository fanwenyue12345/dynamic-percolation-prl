TASK: T011_alpha_resolution_protocol

STATUS: REVIEW

LAST UPDATE: 2026-09-02 Asia/Shanghai

COMPLETED MILESTONES:

- M0 — Reconstructed the independent-review boundary: T010 remains a finite-horizon closure only and its outcome-seen alpha values are excluded.
- M1 — Completed an outcome-blind two-condition wall-clock scout at `M=200`, `p=0.38`, `gamma=1`, `H=100000`, and 64 walkers with EMSD disabled. Only cost logs were saved.
- M2 — Frozen the new 32-run-per-condition direct-EMSD design, run-level curve aggregation, whole-curve bootstrap bands, max-T simultaneous uncertainty rule, and two-decrease/two-increase PASS criterion.
- M3 — Added the deterministic production-independent aggregator and synthetic regression coverage. The fixed RNG seed is `20260902`, percentiles use linear `(n-1)p` interpolation, and the tests cover complete-run-only resampling, grid/positivity rejection, and the all-16 max-T correction.
- M4 — Independent review opened the frozen production gate. Before generating any outcome, compiled the frozen `6b4c7e0` source, recorded its matching SHA-256, compiler/build command, executable SHA-256, and literal per-run production command.
- M5 — Executed the complete authorized campaign: 32 run IDs (101--132) at each of `tau_bond=1000` and `10000`, with the frozen EMSD command. All 64 raw files were produced; the pre-analysis manifest records all 64 SHA-256 values.
- M6 — Invoked the canonical unmodified full-data aggregator. After 1 hour 45 minutes of CPU-active execution it had produced no required analysis artifact or decision; the process was terminated without a code, parameter, or raw-data change. The required conservative decision is NO-GO.

CURRENT MILESTONE: Return the complete raw provenance and the aggregation noncompletion NO-GO for independent review.

CURRENT NUMERICAL RESULT: Raw production is complete (64 manifest-hashed EMSD curves); no alpha, block-slope, contrast, or confidence-bound output exists. Overall status is NO-GO for the alpha-resolution claim because the frozen required aggregation did not complete.

BLOCKERS: The frozen canonical aggregation did not produce its required decision outputs. Do not repair the implementation or reuse this raw campaign under the frozen protocol.

NEXT STEP: Independent review of the raw provenance and operational NO-GO; any follow-up requires a separately authorized outcome-blind protocol.

GIT BRANCH: `agent/physics-research-codex/cdeb6a9b336c`

LATEST COMMIT: `d5f08fea7146bc247205d665a9ad22326e31966a` (pre-production base)
