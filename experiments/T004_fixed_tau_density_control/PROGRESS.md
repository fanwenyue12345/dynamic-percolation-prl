# T004 Fixed-Clock Density Control Progress

TASK: T004 — fixed-`tau_bond=50` density control for T003

STATUS: REVIEW

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- M0: Preregistered the exact p=0.32/p=0.38/p=0.44 association criterion, frozen T003 probe/null and parity-resolved estimator, eight-run design, bootstrap rule, provenance requirement, and non-repair interpretation before any T004 raw data exist.
- M1: Transferred the audited, unmodified T003 runner/reducer and kernel-analysis definitions; compiled both C++ programs with the frozen source ID and passed T004's standalone strict-rank definition tests.
- M2: Retained the eight-run T003 p=0.38/tau=50 reference locally without modification and generated eight overwrite-protected new raw records for each of p=0.32 and p=0.44.
- M3: Reduced all three eight-run conditions with the frozen all-origin structural and parity-resolved velocity estimators; wrote the 24-record SHA256 provenance manifest and processed curves/tables.
- M4: Recomputed the 2,000-draw run-ID bootstrap and obtained the preregistered non-supporting outcome. All nine crossings are uncensored, but `t_struct=(42,42,40)` has a tie while return ranks agree; joint matching-rank support is 0.102, below 0.80.
- M5: Verified all 72 SHA256 values against the 24 local raw records, byte-identity of the transferred runner/reducer, six frozen T003 definition tests, and the T004 rank-definition tests.

CURRENT MILESTONE: Independent-review handoff prepared.

CURRENT NUMERICAL RESULT: At fixed `tau_bond=50`, `(t_struct, t_ret_even, t_ret_odd)` is `(42,28,17)`, `(42,24,11)`, `(40,20,9)` at p=`0.32`, `0.38`, `0.44`; the fixed-clock association criterion is not met because structural ranks are not strict and bootstrap support is 0.102.

BLOCKERS: None.

NEXT STEP: Independent scientific re-review. Do not promote the T003 association to a structural-control mechanism claim from this non-supporting control.

GIT BRANCH: agent/physics-research-codex/8d586b1e25df

LATEST COMMIT: 8b754a7f960d272abc7b36e0b0ecfcf38c4f0fd6 (M2--M5 data, verification, and review packet)
