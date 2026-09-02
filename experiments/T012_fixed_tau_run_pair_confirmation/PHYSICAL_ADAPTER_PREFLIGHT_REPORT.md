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
- a valid declared right-censored `T_E` reaches the estimator as
  `CENSORED_OR_UNDEFINED_CROSSING` and receives
  `NOT_ELIGIBLE_FOR_PRODUCTION`.

The successful synthetic fixture writes all prescribed audit classes:
manifest, estimator table, 10,000 bootstrap rows, 20,000 full-permutation
rows, fixed seeds, raw/source hashes, and `t012-decision-v1`. Its decision is
explicitly `SYNTHETIC_FIXTURE_ONLY`, never a physical classification.

## Frozen source provenance

| Source | SHA-256 |
| --- | --- |
| sealed `scripts/t012_inference.py` | `3be67d18272728e1b1d0163a8706faea7b90a989fa4e6ade3959031921cee18a` |
| adapter `scripts/t012_physical_adapter.py` | `561f251bada7ce68f2a52671bd5924cca882eee27da0db2c107509df90354df7` |
| runner `scripts/run_physical_t012.py` | `6421dbc5aeb60e2fbed5c614fcf150b1c80c837ec8bf2f1aabdf195c1fd613b9` |
| fixture tests `tests/test_physical_adapter.py` | `7b5a1a590104a4abe0e7e0c076b34b0a72d79fa65c15b41325b13764b6d1e462` |

## Reproduction

```bash
python3 -m unittest discover -s experiments/T012_fixed_tau_run_pair_confirmation/tests -v
```

Fresh result: 19 tests passed in 21.810 seconds. The 5 adapter tests invoke the
full fixed 10,000-bootstrap / 20,000-permutation synthetic audit path once.

## Scientific status

This is engineering preflight evidence only. It establishes neither a physical
structure--return association nor a production authorization. Gate D remains
INCONCLUSIVE pending independent review of the contract and adapter.
