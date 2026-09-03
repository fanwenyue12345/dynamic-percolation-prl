# T015 cluster-resolved escape/exploration report

## Question, data, and method

This packet asks how escape statistics depend on the frozen reference-cluster
size using only existing T010 records at M=200, p=0.38, gamma=1, H=100000, 16
independent run IDs, and tau=1000 or 10000.  It does not re-audit or modify the
sealed T010 closure.

For each power-of-two initial-size bin, `survival_hazard.csv` gives the
event-time discrete Kaplan--Meier curve
`S(t|b)=product_{u<=t}(1-d_u/n_u)` and its nonparametric hazard
`h(t|b)=d_t/n_t`, where right-censored episodes remove members from later risk
sets but produce no survival drop.  The restricted mean is
`RMST_H=sum_{t=0}^{H-1}S(t|b)` and `k_eff,H=1/RMST_H`; neither is an
exponential-rate estimate nor an extrapolation beyond H.

The displacement scale is the equal-run walker-local mean completed-episode
increment `m2=<|Delta R|^2>`: within a run each qualifying walker is weighted
equally, then the available run-ID components are weighted equally.
`displacement_m2_run_components` is the number of such run IDs.  This
quantity is computed independently of correlation eligibility.  The reported
correlation factor is inherited from the sealed T010 lag-32 Bartlett
convention, but conditioned on the focal initial size bin:
`g_corr=[m2+2 sum_(l=1)^32(1-l/33) C_l]/m2`.  It is marked resolved only when
at least eight complete run-level components provide every lag; otherwise
`g_corr` and its interval are `NA`, without suppressing `m2`.

## Independent static clock

T010 does not store each frozen reference-cluster topology, so an exact
cluster-by-cluster spectral recomputation is impossible without new data.  The
independent, no-extrapolation alternative uses the median T001 p=0.38 exact
spectral `adaptive_plateau_time` in the same size bin as
`t_explore`.  Consequently, Lambda=RMST_H/t_explore is reported only through
the [32,63] bin; larger bins are explicitly unsupported rather than fitted.

## Main numerical packet

| tau | bin | RMST_H | k_eff,H | m2 | g_corr | t_explore | Lambda |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1000 | [4,7] | 315.78 | 0.003167 | 4.66 | 0.835 [0.651,1.014] | 80 | 3.95 |
| 1000 | [8,15] | 269.44 | 0.003711 | 8.32 | 0.733 [0.667,0.804] | 254 | 1.06 |
| 1000 | [16,31] | 261.51 | 0.003824 | 13.97 | 0.648 [0.598,0.702] | 1101 | 0.238 |
| 1000 | [32,63] | 262.49 | 0.003810 | 20.79 | 0.698 [0.638,0.762] | 2546 | 0.103 |
| 10000 | [32,63] | 1347.66 | 0.000742 | 28.20 | 0.477 [0.276,0.733] | 2546 | 0.529 |

All 18 tau/bin combinations, survival events, hazards, censoring fractions,
run-ID RMST intervals, and static-support flags are in the two CSV outputs.
At tau=10000, correlation is unresolved in bins below [32,63] under the fixed
complete-run/lag-32 criterion; this is an evidence limit, not zero correlation.
Their independently computed displacement scales are retained:

| tau | bin | m2 | m2 run components | g_corr |
|---:|---|---:|---:|---|
| 10000 | [1] | 1.000 | 14 | NA |
| 10000 | [2,3] | 2.076 | 16 | NA |
| 10000 | [4,7] | 4.849 | 16 | NA |
| 10000 | [8,15] | 8.975 | 16 | NA |
| 10000 | [16,31] | 16.601 | 16 | NA |

## Interpretation and limitations

The packet establishes conditioned descriptive escape clocks and finite-run
uncertainty without assuming exponential escape.  It suggests that the
restricted escape/exploration ratio crosses the competition scale across the
supported bins, but it does not establish a size law, tau law, or mechanism.
The static lookup samples validated T001 clusters at M<=32 and should not be
treated as an exact geometry match for T010's M=200 clusters; this is why no
large-bin extrapolation is made.  No trajectory was generated and no alpha
observable was evaluated.

## Reproduce

```bash
python -m unittest experiments/T015_cluster_resolved_escape_exploration/tests/test_cluster_resolved.py -v
python experiments/T015_cluster_resolved_escape_exploration/scripts/analyze_cluster_resolved.py experiments/T015_cluster_resolved_escape_exploration
```
