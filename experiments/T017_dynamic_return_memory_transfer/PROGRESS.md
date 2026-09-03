# T017 progress

TASK: T017 — Dynamic Return-Memory Transfer

STATUS: REVIEW

LAST UPDATE: 2026-09-03

COMPLETED MILESTONES:

- Frozen the immutable T002 source commit, processed-file SHA-256 values, schema, lag range, bootstrap convention, and observed late-lag reporting window in `FROZEN_INPUTS.json` before calculating derived values.
- Validated all 24 frozen input curves: SHA-256, schema, run identity, and complete lags `0..256`.
- Produced the run-resolved curves, independently bootstrapped condition and difference tables, parity accounting, secondary paired sensitivity, report, and validation figures.
- Passed the two focused regression tests, including exact discrete cumulative-sum increments.

CURRENT MILESTONE:

- Packet is committed and awaiting the independent reviewer.

CURRENT NUMERICAL RESULT:

- Finite observed `S(256)` is 0.166135 (static), 0.091173 (dynamic tau=100), and 0.284135 (dynamic tau=10); these are not asymptotic limits.

BLOCKERS:

- No blocker. Raw T002 velocities are intentionally unavailable locally; the sealed processed curves are authorized input.

NEXT STEP:

- Independent review of the finite-horizon descriptive packet before any transfer-object or mechanism work.

GIT BRANCH: agent/physics-research-codex/05c61df71cc1

LATEST COMMIT: 7b643c5250e60f11b992da880def306308e46c9e (bounded T017 packet)
