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
- A first producer implementation was independently found model-incompatible:
  it scanned every edge once per tick instead of executing the canonical
  Poisson-with-replacement local-MC process. It was not used for production.
- Replaced that executable physical path with `cpp/t012_localmc_raw_recorder.cpp`,
  an extension translation unit that includes the canonical PBC source and
  directly calls its seed builder, bond update, and walker update.
- The immutable physical horizon is now `H=4096` (81.92 renewal times), with a
  preproduction expected renewal budget of 157,286,400 attempts across 24
  runs. This choice was made without reading any physical T012 value.
- The focused six-test producer suite passed, including a compiled deterministic
  probe that proves repeated and absent selected edges, source/protocol parity,
  the three-artifact/72-hash fixture handoff, and reader/runner interoperability.
- Complete regression coverage is 27 tests: the existing 21 inference/adapter
  tests passed in 21.788 seconds and the six producer tests passed in 13.073
  seconds. Physical execution remained uninvoked.
- The pre-launch cost envelope now separately freezes the all-grid pair-kernel
  workload: 4,097 grid points (including zero) times 276 unordered pairs times
  80,000 stored-edge states, exactly 90,461,760,000 edge-state terms. This is
  distinct from the 157,286,400 expected local-MC attempts.
- A focused constants-derived regression test rejects a changed horizon, run
  count, or lattice edge count that would desynchronize the configured
  pair-kernel cost. The seven producer tests passed in 12.595 seconds; no
  physical execution mode was invoked.
- The complete 28-test regression passed after the correction: 7 adapter
  tests in 7.485 s, 2 synthetic-preflight tests in 14.850 s, 12 inference
  tests in 0.002 s, and 7 producer tests in 13.187 s. All commands remained
  fixture-only or configuration-only.

CURRENT MILESTONE:

- Complete cost-envelope correction recorded in the immutable configuration,
  contract, and preflight. Full regression verification is complete; independent
  review and major-computation authorization are pending. No physical production
  was launched.

CURRENT NUMERICAL RESULT:

- Synthetic positive fixture: rho_E=rho_O=1, lower bootstrap bounds=1,
  full-permutation p_E=p_O=1/20001, and zero undefined bootstrap draws. The
  pair-aware, PCG-corrected two-run tree is byte-identical. These values are
  fixture validation only, not physical evidence.
- No T012 physical raw manifest, crossing, bootstrap, permutation, or decision
  value exists.

BLOCKERS:

- The 90,461,760,000-term all-grid pair-kernel workload and the associated
  four-hour/single-process resource reservation require independent checking
  and major-computation authorization. The canonical recorder has been
  exercised only through an outcome-blind deterministic protocol probe and
  synthetic fixture handoff; no physical raw artifact has been read or created.

NEXT STEP:

- Reviewer must inspect the fixed-constant pair-kernel budget, conservative
  resource reservation, retained no-horizon-override guard, and full
  regression before deciding whether to seek production authorization.

GIT BRANCH: agent/physics-research-codex/22ac95b95472

LATEST COMMIT: 7d2cbd96562f40457a8ac798b166a8bb9852a6e9 (freeze T012 pair-kernel cost envelope)
