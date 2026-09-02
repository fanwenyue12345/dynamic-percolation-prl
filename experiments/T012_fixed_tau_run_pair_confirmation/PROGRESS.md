# T012 progress

TASK: T012_fixed_tau_run_pair_confirmation synthetic-only preflight

STATUS: COMPLETED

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
- The corrected complete 10,000-bootstrap and 20,000-full-permutation gate
  ran twice in 14.253524708 seconds, producing 77 artifacts per tree with
  byte-identical hashes.

CURRENT MILESTONE:

- Corrected synthetic preflight delivered for independent review.

CURRENT NUMERICAL RESULT:

- Synthetic positive fixture: rho_E=rho_O=1, lower bootstrap bounds=1,
  full-permutation p_E=p_O=1/20001, and zero undefined bootstrap draws. The
  pair-aware, PCG-corrected two-run tree is byte-identical. These values are
  fixture validation only, not physical evidence.

BLOCKERS:

- Gate D remains INCONCLUSIVE until independent review of the corrected
  synthetic preflight; no production authorization is implied.

NEXT STEP:

- Independent reviewer assesses the corrected synthetic-only evidence.

GIT BRANCH: agent/physics-research-codex/2eb8e01cdca7

LATEST COMMIT: 90ded671a10662fa8295ada0d3d8a296bdb34023
