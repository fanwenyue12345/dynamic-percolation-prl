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

## Phase-B production result (frozen protocol)

The approved protocol was then run unchanged for 16 independent run IDs at
each permitted `tau_bond`, with `M=200`, `p=0.38`, `gamma=1`, `H=100000`, and
eight selected walkers per run.  The sole uncertainty unit is the run ID; all
listed intervals are the fixed 10,000-resample run bootstrap.  The compiled
source identifier is `5cc7f7446dc00531fe534d0f2d1024eabfab7cba`.

| tau_bond | completed episodes/run | restricted KM mean T | D_episode (95% CI) | D_direct,H (95% CI) | D_episode - D_direct,H (95% CI) |
|---:|---:|---:|---:|---:|---:|
| 1000 | 2827--2975 | 274.13 | 0.005899 [0.005626, 0.006173] | 0.006704 [0.005052, 0.008371] | -0.000805 [-0.002337, 0.000710] |
| 10000 | 442--600 | 1678.09 | 0.001034 [0.000893, 0.001170] | 0.001057 [0.000721, 0.001401] | -0.000022 [-0.000275, 0.000218] |

The exact episode decomposition is numerically closed at both conditions:
the maximum ensemble residual is zero in the exported precision, and direct
and reconstructed local exponents agree exactly in the exported table.  The
upper 95% bootstrap bounds for terminal censoring are 0.00275 (tau=1000) and
0.01658 (tau=10000), below the frozen 0.05 criterion.  The fixed lag-32,
walker-local Bartlett closure is used in `D_episode`; the uncorrelated value
is retained only as the requested diagnostic.

The fixed alpha rule yields `(t_min,t_rec)=(239,240)` at tau=1000 and
`(1093,1102)` at tau=10000.  At each `t_rec`, accumulated escape MSD exceeds
within-episode MSD, and the required internal-exponent decrease is 0.557 and
9.660, respectively.  No smoothing, replacement time window, or additional
observable was introduced.

## Frozen decision

**PASS** at both tau values.  Every preregistered decomposition, finite
escape-statistics, closure-agreement, and alpha-valley gate is met.  This is a
bounded pilot result at the specified parameters, not a reopened T007/T008/T009
single-bond mechanism claim and not a broader parameter-scan conclusion.

## Phase-B reproduction and provenance

```bash
g++ -std=c++11 -O2 -Wall -Wextra -pedantic \
  '-DD001_SOURCE_CODE_ID="5cc7f7446dc00531fe534d0f2d1024eabfab7cba"' \
  simulation/dynamic_pbc/main_localmc_pbc_t002.cpp \
  -o experiments/T010_cluster_episode_escape_transport/t010_simulator

cd experiments/T010_cluster_episode_escape_transport
for tau in 1000 10000; do
  for run in $(seq 1 16); do
    ./t010_simulator --m 200 --p 0.38 --tau "$tau" --gamma 1 --run "$run" \
      --max-time 100000 --n-particles 8 --episode-walkers 8 \
      --episode-output "production/raw/tau_${tau}/run$(printf '%02d' "$run")" \
      --runs-dir "production/emsd/tau_${tau}/run$(printf '%02d' "$run")"
  done
done
python3 scripts/aggregate_phase_b.py .
```

`production/analysis/provenance.json` records the frozen source commit,
source and aggregator hashes, parameters, and SHA-256 for every raw input.

## Reproduction

```bash
simulation/dynamic_pbc/tests/run_tests.sh
python3 -m unittest experiments/T010_cluster_episode_escape_transport/tests/test_aggregate_scout.py -v
python3 experiments/T010_cluster_episode_escape_transport/scripts/aggregate_scout.py \
  experiments/T010_cluster_episode_escape_transport/scout/raw \
  experiments/T010_cluster_episode_escape_transport/scout/scout_summary.csv
python3 experiments/T010_cluster_episode_escape_transport/scripts/aggregate_phase_b.py \
  experiments/T010_cluster_episode_escape_transport
```
