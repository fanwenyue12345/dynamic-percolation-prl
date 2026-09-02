# T012 progress

TASK: T012_fixed_tau_run_pair_confirmation synthetic-only preflight

STATUS: RUNNING

LAST UPDATE: 2026-09-03

COMPLETED MILESTONES:

- Approved inference plan recorded in the controller issue.
- Clean pinned checkout created at commit `6b4c7e050b01d8db95494e5811b66d2ad87b8414`.
- Synthetic-only package and failing contract tests established.
- Prior simplified preflight was independently found INCONCLUSIVE: it reduced
  the donor-pair kernel to a per-run component and omitted PCG-XSL-RR output.
- New red fixtures demonstrated both defects: the asymmetric duplicate-slot
  pair baseline failed and the prior shifted-LCG output failed the PCG vector.
- The corrected implementation now preserves ordered `K(left,right)` values,
  duplicate multiplicities, retained single-ID/censored failures, anti-paired
  decision failure, and a fixed PCG-XSL-RR reference vector.
- The corrected 14-test suite passes in 14.595 seconds before the complete
  artifact regeneration gate.

CURRENT MILESTONE:

- Regenerate and hash the complete two-run synthetic preflight using the
  corrected pair kernel and PCG stream.

CURRENT NUMERICAL RESULT:

- Unit-level synthetic contract only: all 14 tests pass. The complete corrected
  performance and byte-identical result is pending regeneration.

BLOCKERS:

- Gate D remains INCONCLUSIVE until the corrected complete performance and
  byte-identical artifact evidence is independently reviewed.

NEXT STEP:

- Run the complete corrected synthetic preflight twice, commit/push its exact
  artifacts and hashes, then request independent review.

GIT BRANCH: agent/physics-research-codex/2eb8e01cdca7

LATEST COMMIT: pending correction-fixture commit
