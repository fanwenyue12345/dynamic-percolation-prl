# T012 progress

TASK: T012_fixed_tau_run_pair_confirmation physical production readiness audit

STATUS: REVIEW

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
- A separate outcome-blind adapter now validates the exact 24-ID / 72-artifact
  raw contract and converts accepted records deterministically to `RunPacket`s
  without changing the sealed estimator.
- New tests were written first and observed failing because the adapter module
  did not exist. The focused five-test adapter suite then passed, including
  malformed-ID, missing-file, SHA-256 mismatch, and right-censoring failures.
- The full 19-test suite passed in 21.810 seconds. The synthetic raw-shaped
  fixture ran the fixed 10,000-bootstrap / 20,000-permutation output path.
- The independent adapter review identified a pre-production integrity gap:
  runtime estimator bytes were recorded but not asserted against the sealed
  SHA-256, and physical outcome labels were ambiguous.
- New red tests showed both gaps. The correction now verifies the inference
  hash before manifest/raw access and maps physical results to `PASS` or
  `FAIL_INCONCLUSIVE`; synthetic fixtures remain `SYNTHETIC_FIXTURE_ONLY`.
- The full 21-test T012 suite passed in 21.642 seconds after the correction.
- Added the missing simulator-side PBC raw producer and safe launcher. It
  records initial then post-renewal/post-walker integer ticks, finalizes
  directed ordered donor kernels, writes exactly three files per run, and
  emits the immutable 72-hash manifest.
- New red tests first established the missing producer boundary. The focused
  producer suite now covers clock ordering, all artifact roles, manifest hash
  handoff, reader/runner interoperability, and non-executing CLI configuration.
- The complete 26-test T012 suite passed in 29.393 seconds with physical
  execution uninvoked.

CURRENT MILESTONE:

- Raw producer implemented; complete regression verification and independent
  review are pending. No physical production was launched.

CURRENT NUMERICAL RESULT:

- Synthetic positive fixture: rho_E=rho_O=1, lower bootstrap bounds=1,
  full-permutation p_E=p_O=1/20001, and zero undefined bootstrap draws. The
  pair-aware, PCG-corrected two-run tree is byte-identical. These values are
  fixture validation only, not physical evidence.
- No T012 physical raw manifest, crossing, bootstrap, permutation, or decision
  value exists.

BLOCKERS:

- Independent review is required before irreversible production. The new
  adapter has been exercised only with synthetic fixtures; no physical raw
  artifact has been read or created.

NEXT STEP:

- Reviewer must inspect the simulator-side producer, post-renewal clock,
  directed-kernel finalization, and execution guard before run allocation.

GIT BRANCH: agent/physics-research-codex/250a7d536f6a

LATEST COMMIT: 59555d74c835341991080704694f066df67baa24 (runtime hash integrity correction)
