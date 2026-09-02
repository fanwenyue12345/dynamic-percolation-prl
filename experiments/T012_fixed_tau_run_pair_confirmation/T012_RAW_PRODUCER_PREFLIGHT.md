# T012 canonical raw-recorder outcome-blind preflight

## Scope

This preflight compiled and exercised only the deterministic, small-lattice
protocol probe in `cpp/t012_localmc_raw_recorder.cpp`, plus the existing
synthetic raw-shaped fixture. It did not invoke `--execute-physical`, create
or read a physical raw artifact, allocate IDs 201--224, or calculate a
physical association.

## Model-fidelity evidence

- The recorder is a C++ extension translation unit that includes the canonical
  `simulation/dynamic_pbc/main_localmc_pbc_t002.cpp`, rather than reimplementing
  an independent per-edge Python renewal process.
- Its production loop calls canonical `build_run_seed`, `local_mc_update`, and
  `walkers_step` in that order. Thus every positive tick uses a Poisson number
  of uniformly-with-replacement selected edge updates followed by the canonical
  walker update and only then records the observables.
- The deterministic probe reports two selections of stored edge 1 and zero
  selections of stored edge 0. This cannot be represented by an all-edge sweep
  and tests the repeat/no-selection behavior directly.
- The horizon is frozen at `H=4096` prior to production. The configuration
  reports 157,286,400 expected local-MC attempts for 24 runs; this is a
  resource envelope and not an outcome-based stopping criterion.

## Contract handoff evidence

- Existing fixture tests still write 24 ordered IDs, exactly three artifacts
  each, and a 72-SHA-256 manifest.
- The unchanged reader validates that manifest and the unchanged sealed runner
  returns `SYNTHETIC_FIXTURE_ONLY` for fixture input.
- The physical launcher compiles the C++ recorder only under explicit
  `--execute-physical`; it then permits only the exact three files per run and
  hashes them into the same manifest schema before the reader revalidates it.

## Source provenance

| Source | SHA-256 |
| --- | --- |
| canonical local-MC source | `bb9e35267b773279374e862df606dee56a693d66a6e15ef06561a1c62a58e137` |
| canonical recorder extension | `ef96b07ceb87246aa491ce3c25810a13c6a9f7570b0acb5cb0fbad1be6d32383` |
| producer launcher/finalizer | `3ccd71dbb9d7fbb20fdcd21284d284c559c0d86a0653d1812303cb1a59456039` |
| producer CLI | `5da7767351921acde6f32d955e6a3bf8f2c97fa95e8c1687ab5634880ab46273` |
| producer tests | `d2143ad719eeb96cac046ff6eb842de3a5598f04d7a8cd7f00ec8b8be631185b` |
| sealed estimator | `3be67d18272728e1b1d0163a8706faea7b90a989fa4e6ade3959031921cee18a` |

## Reproduction

```bash
python3 -m unittest experiments/T012_fixed_tau_run_pair_confirmation/tests/test_t012_raw_producer.py -v
python3 -m unittest discover -s experiments/T012_fixed_tau_run_pair_confirmation/tests -v
python3 experiments/T012_fixed_tau_run_pair_confirmation/scripts/run_t012_raw_producer.py --print-production-configuration
```

The production command is intentionally documented but was not invoked:

```bash
python3 scripts/run_t012_raw_producer.py --execute-physical --output /path/to/empty/output
```
