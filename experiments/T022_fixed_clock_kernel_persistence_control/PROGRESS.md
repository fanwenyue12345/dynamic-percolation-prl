# T022 progress
TASK: T022_fixed_clock_kernel_persistence_control
STATUS: REVIEW
LAST UPDATE: 2026-09-03
COMPLETED MILESTONES: Complete pre-trajectory preregistration committed; historical T003 runner/reducer restored with immutable hashes; isolated `--static` branch and focused source/provenance tests added; exactly two excluded p=0.30, run-ID-0 preflights completed and schema/hash metadata validated; deterministic reduction/bootstrap code committed before production; the sole 32-record production packet completed; raw metadata and hashes packaged; frozen criteria applied; immutable 32-record production archive and manifest-hash verifier added without rerunning production or analysis.
CURRENT MILESTONE: Archival-only reproducibility correction is ready for independent review.
CURRENT NUMERICAL RESULT: `t_struct(0.30)=42`, `t_struct(0.45)=41`; `Delta M=(14.9218,32.9880)` and `W=(14.7708,32.2627)` for p=(0.30,0.45). All reconstruction z-scores are <=2. The two joint anti-ordering fractions are 0.6395, below PASS 0.80 and above falsification 0.20; frozen outcome INCONCLUSIVE.
BLOCKERS: None for the archival correction. The outcome does not support a post-hoc extension.
NEXT STEP: Independently verify the committed archive against the frozen provenance manifest; no new trajectory or analysis is authorized.
GIT BRANCH: agent/physics-research-codex/78c8bb74e3cf
LATEST COMMIT: pending archival-correction commit
