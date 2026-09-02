# T011 production handoff packet

## Reviewer checks

- Confirm that run IDs 101--132 are disjoint from T010 and that only complete
  run-level curves enter the bootstrap.
- Confirm the exact source/build command, output grid, 64-walker within-run
  averaging, and source/raw hashing requirement.
- Confirm the renewal-scaled block edges, OLS definitions, minimum-nine-sample
  guard, `delta=0.10`, and simultaneous max-T lower bounds.
- Run `python3 -m unittest tests/test_aggregate_alpha.py -v` from this task
  directory to verify the frozen bootstrap seed, percentile convention,
  complete-run guard, malformed-grid guards, and all-16 max-T construction.
- Confirm that two decreases plus two increases are required in one fixed
  five-block sequence, separately at both tau values.
- Confirm the complete 64-file raw manifest in `production/raw_sha256.txt` and
  the source/build/command provenance in `production/PROVENANCE.md`.
- Confirm that no `production/analysis/` result exists and that canonical
  aggregation noncompletion is correctly treated as a conservative NO-GO, not
  repaired after outcomes.
- Confirm that this operational NO-GO makes no alpha, causal, asymptotic,
  transport, or manuscript claim and leaves T010 untouched.

## Decision requested

Independently review the raw provenance and noncompletion record. No alpha
claim is licensed; any future redesign requires a separately authorized,
outcome-blind protocol rather than a repair to this frozen campaign.
