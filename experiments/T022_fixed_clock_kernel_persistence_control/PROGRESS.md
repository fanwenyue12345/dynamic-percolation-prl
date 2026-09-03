# T022 progress
TASK: T022_fixed_clock_kernel_persistence_control
STATUS: RUNNING
LAST UPDATE: 2026-09-03
COMPLETED MILESTONES: Complete pre-trajectory preregistration committed; historical T003 runner/reducer restored with immutable hashes; isolated `--static` branch and focused source/provenance tests added; exactly two excluded p=0.30, run-ID-0 preflights completed and schema/hash metadata validated; production is authorized.
CURRENT MILESTONE: Deterministic T022-only reduction/bootstrap code and focused synthetic tests are verified; commit and push this outcome-blind checkpoint before the single production packet is launched.
CURRENT NUMERICAL RESULT: Dynamic T022 raw probe masks and velocities exactly match the d5de2c5 runner at p=0.30, run_id=0, burn-in 512, record 1024. Excluded preflights measured dynamic wall/CPU 1.09/0.03 s and static wall/CPU <0.01/<0.01 s; four-condition extrapolation is 2.18 wall s and 0.06 CPU s by the declared two-times-sum rule.
BLOCKERS: None. The independent preflight review authorized production.
NEXT STEP: Verify and commit the reduction code, then execute the frozen packet exactly once.
GIT BRANCH: agent/physics-research-codex/25ec75d51de4
LATEST COMMIT: e78fe90b (cherry-picked source/preflight readiness checkpoint)
