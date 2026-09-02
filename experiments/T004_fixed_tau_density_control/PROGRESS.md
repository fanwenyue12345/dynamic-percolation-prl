# T004 Fixed-Clock Density Control Progress

TASK: T004 — fixed-`tau_bond=50` density control for T003

STATUS: RUNNING

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- M0: Preregistered the exact p=0.32/p=0.38/p=0.44 association criterion, frozen T003 probe/null and parity-resolved estimator, eight-run design, bootstrap rule, provenance requirement, and non-repair interpretation before any T004 raw data exist.
- M1: Transferred the audited, unmodified T003 runner/reducer and kernel-analysis definitions; compiled both C++ programs with the frozen source ID and passed T004's standalone strict-rank definition tests.

CURRENT MILESTONE: M1 implementation and definition-test transfer committed and pushed; raw generation is next.

CURRENT NUMERICAL RESULT: No T004 trajectory has been generated. The p=0.38 reference remains the independently reviewed T003 result at `tau_bond=50`.

BLOCKERS: None.

NEXT STEP: Copy the retained T003 p=0.38/tau=50 raw reference locally, generate the two preregistered new density conditions, and reduce/aggregate all three conditions.

GIT BRANCH: agent/physics-research-codex/8d586b1e25df

LATEST COMMIT: 52c3ce9e0f546d9cdd5eebb47789e2361484dd08 (M0 preregistration)
