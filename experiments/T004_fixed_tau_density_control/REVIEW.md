# T004 Independent-Review Handoff

## Scope

Audit the fixed-`tau_bond=50` density control against the committed
`PREREGISTRATION.md`. The predeclared result is non-supporting; do not repair
or replace the association criterion after inspecting the outcome.

## Required checks

1. Compare `t003_probe_runner.cpp` and `t003_raw_reducer.cpp` byte-for-byte to
   their T003 sources at `d5de2c521950ebb35c4d7c9d62d867cb7282cb72`.
2. Recompile the runner/reducer with `T003_SOURCE_COMMIT` equal to
   `6b4c7e050b01d8db95494e5811b66d2ad87b8414`.
3. Run the six frozen T003 definition tests and T004's strict-rank test.
4. Match all 72 SHA256 values in `data/processed/provenance.json` against the
   24 locally retained raw records. Confirm that all conditions have eight run
   IDs and `tau_bond=50`.
5. Rerun `aggregate_t004.py` from the reduced curves and raw records. Verify
   `tables/decay_summary.csv`, `REPORT.md`, and the bootstrap support fraction.
6. Verify that parity is never pooled and that the all-distinct-run structural
   null is recomputed under each run-ID bootstrap weighting.

## Frozen numerical outcome

| condition | p | t_struct | t_ret,even | t_ret,odd |
|---|---:|---:|---:|---:|
| p032 | 0.32 | 42 | 28 | 17 |
| p038_reference | 0.38 | 42 | 24 | 11 |
| p044 | 0.44 | 40 | 20 | 9 |

The structural vector has a tie and therefore no strict rank. The even and odd
return vectors both have the rank `(p044, p038_reference, p032)`. The frozen
joint-rank bootstrap support fraction is `0.102`, below the preregistered
`0.80` threshold. This is a non-supporting control outcome, not a mechanism or
transport claim.
