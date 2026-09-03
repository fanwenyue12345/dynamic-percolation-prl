# T022 progress
TASK: T022_fixed_clock_kernel_persistence_control
STATUS: REVIEW
LAST UPDATE: 2026-09-03
COMPLETED MILESTONES: Complete pre-trajectory preregistration committed; historical T003 runner/reducer restored with immutable hashes; isolated `--static` branch and focused source/provenance tests added; exactly two excluded p=0.30, run-ID-0 preflights completed and schema/hash metadata validated.
CURRENT MILESTONE: Report source/preflight readiness to independent review; production is not launched.
CURRENT NUMERICAL RESULT: Dynamic T022 raw probe masks and velocities exactly match the d5de2c5 runner at p=0.30, run_id=0, burn-in 512, record 1024. Excluded preflights measured dynamic wall/CPU 1.09/0.03 s and static wall/CPU <0.01/<0.01 s; four-condition extrapolation is 2.18 wall s and 0.06 CPU s by the declared two-times-sum rule.
BLOCKERS: No numeric configured cost limit is recorded in the checkout, so no formal threshold comparison is possible. Production remains unlaunched by instruction.
NEXT STEP: Reviewer assesses the documented preflight readiness/cost, then delegates any production decision separately.
GIT BRANCH: agent/physics-research-codex/80d61ae4501b
LATEST COMMIT: d54083b05b6897d7d52f96da740669742e1c832a (source checkpoint; preflight report pending commit)
