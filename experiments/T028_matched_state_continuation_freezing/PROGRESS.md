# T028 matched-state continuation/freezing progress

TASK: T028_matched_state_continuation_freezing
STATUS: RUNNING
LAST UPDATE: 2026-09-08
COMPLETED MILESTONES: Authorised protocol recovered; exact-primitives task-local checkpoint/fork runner and isolated replay contract implemented; the original pre-outcome selection lock was committed; a checkpoint-state review found that it lacked the 63 untagged walker positions needed to preserve the unified RNG stream; V2 preserves every locked seed/origin/weight/criterion and records all 64 walker positions.
CURRENT MILESTONE: Commit and push the V2 technical checkpoint revision before any V2 A/B fork outcome is run.
CURRENT NUMERICAL RESULT: V1 lock sha256=de4b67dace608ce67350202806c379e69fd6bf3565525b34bf96df3a738663f3; V2 has the same 6 parent runs, 16 masks each, 96 checkpoints, selection counts and weights, with complete all-walker replay state.
BLOCKERS: None. V1 branch outputs are excluded because V1's tagged-only checkpoint did not preserve intended branch marginals; V2 corrects only that representation, without changing the locked sampling design.
NEXT STEP: After V2 revision commit/push, replay one V2 checkpoint per parent and run only the unchanged locked A/B forks plus the fixed C comparison.
GIT BRANCH: agent/physics-research-codex/2f80cdba06ec
LATEST COMMIT: 6010817aa4c4e3afc62158d3e2b64b46779c6458
