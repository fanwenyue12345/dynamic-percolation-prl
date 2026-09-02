# T010 implementation and outcome-blind scout report

## What was done

An opt-in frozen-component episode clock was added to the audited PBC simulator. It tests membership only after renewal followed by the unchanged walker update. Periodic toy tests cover opening, closing, immediate and delayed exit, re-entry, periodic membership, censoring, and indexing. The legacy D001 recorder-invariance suite remains green.

The permitted scout used `M=200`, `p=0.38`, `gamma=1`, `H=100000`, 32 selected walkers, and run IDs 1--4 at each tau. EMSD was disabled. Only episode counts, completed-duration quantiles, censoring, initial-size histograms, and cost were written.

## Blind diagnostics used to freeze Phase B

| tau_bond | runs | mean completed episodes/run | mean censoring | median q90 duration | median wall seconds |
|---:|---:|---:|---:|---:|---:|
| 1000 | 4 | 11795.5 | 0.00271 | 562.5 | 0.350 |
| 10000 | 4 | 1998.25 | 0.01578 | 3396.4 | 0.098 |

These diagnostics fix the common horizon only. They contain no MSD, alpha, diffusion, closure, or hypothesis-agreement result.

## Reproduction

```bash
simulation/dynamic_pbc/tests/run_tests.sh
python3 -m unittest experiments/T010_cluster_episode_escape_transport/tests/test_aggregate_scout.py -v
python3 experiments/T010_cluster_episode_escape_transport/scripts/aggregate_scout.py \
  experiments/T010_cluster_episode_escape_transport/scout/raw \
  experiments/T010_cluster_episode_escape_transport/scout/scout_summary.csv
```
