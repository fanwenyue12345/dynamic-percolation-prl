# T012 progress

TASK: T012_fixed_tau_run_pair_confirmation physical production readiness audit

STATUS: BLOCKED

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
- The independently reviewed sealed commit `27ab949b351f21376938f72166f99c0a38c536f6`
  was materialized without modification and inspected for the authorized
  physical-production interface.
- The audit confirmed that the sealed package contains only the synthetic
  preflight runner and its 72 synthetic fixture files; it contains neither a
  physical raw-data reader nor a production command that constructs physical
  `RunPacket` inputs for the estimator.

CURRENT MILESTONE:

- Production readiness audit completed; no physical production was launched.

CURRENT NUMERICAL RESULT:

- Synthetic positive fixture: rho_E=rho_O=1, lower bootstrap bounds=1,
  full-permutation p_E=p_O=1/20001, and zero undefined bootstrap draws. The
  pair-aware, PCG-corrected two-run tree is byte-identical. These values are
  fixture validation only, not physical evidence.
- No T012 physical raw manifest, crossing, bootstrap, permutation, or decision
  value exists.

BLOCKERS:

- The reviewed source explicitly declares itself synthetic-only and exposes no
  physical-input reader. The preflight runner itself writes fabricated raw
  records and cannot be pointed at physical paths. Constructing physical
  `RunPacket`s, generating raw records, or emitting the requested production
  artifacts would require a new production runner/loader and an artifact schema
  that were not frozen or independently reviewed. The current instruction
  forbids that source change.

NEXT STEP:

- Reviewer must either provide/identify the separately sealed physical runner
  and artifact contract, or explicitly authorize an implementation-and-review
  step before any irreversible raw production.

GIT BRANCH: agent/physics-research-codex/4b4d928b9cc6

LATEST COMMIT: 27ab949b351f21376938f72166f99c0a38c536f6
