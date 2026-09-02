# T004 Temporal-Surrogate Intervention Progress

TASK: T004 — paired temporal surrogate at `tau_bond=100`

STATUS: RUNNING

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Frozen the intervention, analysis, bootstrap, acceptance, raw-data boundary,
  and source configuration in commit `f5bebb307f88cac71daf53c1e7d1808c7e9ea7c3`
  before any T004 trajectory generation.
- Added tested paired-bootstrap estimator helpers in commit
  `5a7559c4c3c12d138d73d8c491eb3e7bde856a9c`.
- Compiled the full-frame recorder and completed overwrite-protected run-01
  smoke generation: `frames.bin` (20,480,000 bytes), `permutation.bin`
  (4,096 bytes), and two 131,072-byte velocity streams.

CURRENT MILESTONE: Implement the full eight-run reducer and paired aggregation without changing the frozen protocol.

CURRENT NUMERICAL RESULT: None; one raw recorder smoke run exists but no decay-time analysis has been performed.

BLOCKERS: None.

NEXT STEP: Generate the remaining seven paired raw histories, reduce both arms, and run the frozen paired bootstrap.

GIT BRANCH: agent/physics-research-codex/t004-temporal-surrogate

LATEST COMMIT: 8359f1770264e5719bd5b17a6c3a5e3e3e3a08e5
