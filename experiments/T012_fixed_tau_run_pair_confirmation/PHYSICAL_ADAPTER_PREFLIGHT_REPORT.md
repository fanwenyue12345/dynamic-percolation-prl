# T012 physical adapter synthetic-only preflight

## Scope

This preflight validates the new recorder-reader-runner interface using only
temporary deterministic synthetic raw-shaped fixtures. No physical output was
read, no simulator was compiled or launched, and no IDs were allocated.

## Input contract exercised

The fixture creates an immutable `t012-physical-manifest-v1` containing the
ordered ID universe 201--224 and exactly three SHA-256-pinned artifacts per
run: metadata, structural curves, and return curves. The test checks 72 raw
hash entries and deterministic conversion to 24 sealed-estimator `RunPacket`s.

The preflight intentionally exercises four fail-closed paths:

- an altered ID universe is rejected at manifest validation;
- a missing raw artifact is rejected before packet construction;
- changed raw bytes with a stale hash are rejected before packet construction;
- a mismatched runtime estimator SHA-256 is rejected before the manifest is
  opened, so raw loading and estimator evaluation cannot occur;
- a valid declared right-censored `T_E` reaches the estimator as
  `CENSORED_OR_UNDEFINED_CROSSING` and receives
  a fail-closed decision with `statistical_gates_pass: false`.

The successful synthetic fixture writes all prescribed audit classes:
manifest, estimator table, 10,000 bootstrap rows, 20,000 full-permutation
rows, fixed seeds, raw/source hashes, and `t012-decision-v1`. Its decision is
explicitly `SYNTHETIC_FIXTURE_ONLY`, never a physical classification.
The decision mapper is separately tested without raw input: physical gate
success maps to `PASS`, physical gate failure to `FAIL_INCONCLUSIVE`, and
synthetic fixtures remain `SYNTHETIC_FIXTURE_ONLY`.

## Frozen source provenance

| Source | SHA-256 |
| --- | --- |
| sealed `scripts/t012_inference.py` | `3be67d18272728e1b1d0163a8706faea7b90a989fa4e6ade3959031921cee18a` |
| adapter `scripts/t012_physical_adapter.py` | `561f251bada7ce68f2a52671bd5924cca882eee27da0db2c107509df90354df7` |
| runner `scripts/run_physical_t012.py` | `2243348c1bad0d762bf8ea28540ecbd0889f3755760a77fbde5b64f6f984f9d5` |
| fixture tests `tests/test_physical_adapter.py` | `7531a002d9264ea8d13274a9ba8eb58ae2711badfcf8d09f67d26a700f6f1890` |

## Reproduction

```bash
python3 -m unittest discover -s experiments/T012_fixed_tau_run_pair_confirmation/tests -v
```

Fresh corrected result: 21 tests passed in 21.642 seconds. The adapter tests
invoke the full fixed 10,000-bootstrap / 20,000-permutation synthetic audit
path once.

## Scientific status

This is engineering preflight evidence only. It establishes neither a physical
structure--return association nor a production authorization. Gate D remains
INCONCLUSIVE pending independent review of the contract and adapter.
