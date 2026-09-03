# T022 progress
TASK: T022_fixed_clock_kernel_persistence_control
STATUS: RUNNING
LAST UPDATE: 2026-09-03
COMPLETED MILESTONES: Complete pre-trajectory preregistration committed; historical T003 runner/reducer restored with immutable hashes; isolated `--static` branch and focused source/provenance tests added.
CURRENT MILESTONE: Run exactly two excluded run-ID-0 preflights at p=0.30, then validate raw schema/hash metadata and measure cost.
CURRENT NUMERICAL RESULT: Dynamic T022 raw probe masks and velocities exactly match the d5de2c5 runner at p=0.30, run_id=0, burn-in 512, record 1024; static test records zero bond-update attempts.
BLOCKERS: None. Production remains prohibited pending the preflight cost report.
NEXT STEP: Execute run_preflight.sh once; do not reduce, bootstrap, compare, or create production raw data.
GIT BRANCH: agent/physics-research-codex/80d61ae4501b
LATEST COMMIT: pending source/preflight checkpoint
