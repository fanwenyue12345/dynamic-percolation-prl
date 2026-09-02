# T011 pre-production review packet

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
- Confirm that the protocol makes no production, alpha, causal, asymptotic, or
  manuscript claim before independent approval.

## Decision requested

Approve or correct the preregistration before any T011 production command is
issued.  The authorized scope is design plus the already completed
outcome-blind cost scout only.
