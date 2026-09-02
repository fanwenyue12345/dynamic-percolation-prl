# T012 raw-producer outcome-blind preflight

## Scope

The preflight exercised only a deterministic small PBC toy recorder and a
synthetic raw-shaped 24-entry fixture. It did not invoke physical execution,
read physical artifacts, allocate physical IDs, or calculate a physical
association.

## Evidence

- The toy recorder test verifies the exact event sequence: one `initial_sample`
  at tick zero, followed at every tick by `renew_bonds`, `walker_step`, and
  `post_walker_sample`.
- The synthetic producer writes IDs 201--224 in order, exactly three files per
  ID, and a manifest containing exactly 72 SHA-256 entries.
- The unchanged adapter validates the produced manifest; the unchanged runner
  consumes it and returns `SYNTHETIC_FIXTURE_ONLY`.
- The direct CLI configuration command prints the fixed physical setting and
  does not execute the producer.

## Source provenance

| Source | SHA-256 |
| --- | --- |
| sealed estimator | `3be67d18272728e1b1d0163a8706faea7b90a989fa4e6ade3959031921cee18a` |
| raw producer | `33f33b3874ac987f47762abe8cf7a7b0cf97360b6890b7956a9d6255c06775f9` |
| producer CLI | `a487c08649c176349b0785547afd35b849f4a809700b5405e4ff95b9d14c4fa4` |
| producer tests | `25b58d9182fd1d8a618661857f9e7944c7e22def596aad1003e4d4833f6223e8` |

## Reproduction

```bash
python3 -m unittest discover -s experiments/T012_fixed_tau_run_pair_confirmation/tests -v
python3 experiments/T012_fixed_tau_run_pair_confirmation/scripts/run_t012_raw_producer.py --print-production-configuration
```

The production command is documented but intentionally not executed.

Fresh result: 26 T012 tests passed in 29.393 seconds; the five producer tests
are included in that count.
