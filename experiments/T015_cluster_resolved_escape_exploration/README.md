# T015 cluster-resolved escape/exploration packet

This is an existing-data-only analysis of T010 episode records.  It does not
alter T010 or generate trajectories.  `FROZEN_INPUTS.json` fixes the source
hashes, bins, horizon, bootstrap, censored Kaplan--Meier estimator, and static
spectral lookup before execution.

Run:

```bash
python -m unittest experiments/T015_cluster_resolved_escape_exploration/tests/test_cluster_resolved.py -v
python experiments/T015_cluster_resolved_escape_exploration/scripts/analyze_cluster_resolved.py experiments/T015_cluster_resolved_escape_exploration
```

The static exploration clock is deliberately reported only for size bins
covered by T001's p=0.38 exact spectral table; unsupported bins are `NA`.

`cluster_summary.csv` reports `displacement_m2` independently of correlation:
it is the equal-run mean of each run's walker-local completed-episode mean.
`displacement_m2_run_components` records the number of contributing run IDs.
The lag-32 factor and its interval remain `NA` unless the pre-fixed complete
run/lag-32 eligibility criterion is met.
