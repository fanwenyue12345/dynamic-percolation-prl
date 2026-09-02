# T012 progress

TASK: T012_fixed_tau_run_pair_confirmation synthetic-only preflight

STATUS: REVIEW

LAST UPDATE: 2026-09-03

COMPLETED MILESTONES:

- Approved inference plan recorded in the controller issue.
- Clean pinned checkout created at commit `6b4c7e050b01d8db95494e5811b66d2ad87b8414`.
- Synthetic-only package and failing contract tests established.
- All nine frozen synthetic fixtures passed from the pinned clean checkout.
- The full 10,000-bootstrap and 20,000-full-permutation workload was run twice
  with byte-identical artifact trees in 72.80604725 seconds.

CURRENT MILESTONE:

- Independent review of the sealed preflight evidence.

CURRENT NUMERICAL RESULT:

- Synthetic positive fixture: rho_E=rho_O=1, lower bootstrap bounds=1,
  full-permutation p_E=p_O=1/20001, and zero undefined bootstrap draws.
  These values are fixture validation only, not physical evidence.

BLOCKERS:

- None at design stage.

NEXT STEP:

- Reviewer decides whether the preflight evidence clears the implementation and
  production authorization gate.

GIT BRANCH: agent/physics-research-codex/2003460f228c

LATEST COMMIT: 042f8da4f2f637b72912fe817cf6e5b0cc8e43db
