# T014 original-alpha valley validation report

## Scientific question and hypothesis

Does the alpha valley remain statistically resolved across the independent T011
runs when alpha is calculated using the unchanged historical manuscript
estimator?  The frozen PASS criterion required both
`alpha_early - alpha_valley > 0` and `alpha_late - alpha_valley > 0`, each with
a simultaneous one-sided 95% lower bound above zero, for each tau condition.

## Frozen provenance and estimator audit

The exact estimator is
`reference_material/legacy_analysis/pbc_mc_bundle/scripts/alfa_localmc_pbc_cpp.py`,
function `local_log_slope`, SHA-256
`f929c50ecd253c8a8fd83474f6ad63bcc7c44b2d88bee108946bc82d474fd5ec`.
Its unchanged defaults are `WINDOW_DECADES=0.3`, `MIN_POINTS=10`, and
`SMOOTH_WINDOW=5`.  Direct inspection shows that it filters finite positive
MSD/time entries, fits unweighted local OLS slopes of `log10(MSD)` versus
`log10(t)` in symmetric plus/minus-0.3-decade windows, requires ten points,
edge-pads any missing interior values, and applies its five-point moving
average.

`FROZEN_PACKET.json` seals this source and the two historical aggregate
MSD/alpha discovery pairs.  Those discovery inputs are from commit `0b63d8e`
(2026-09-01), whereas the independent T011 confirmation curves are from commit
`536355b` (2026-09-02).  The packet, intervals, seed, and count were committed
as `af5575a` before this task read T011 numerical curves.  The confirmation
adapter calls the historical function itself; the fixed-synthetic regression
test compares both returned arrays bit-for-bit.

## Method and fixed parameters

- T011 inputs: M=200, p=0.38, gamma=1; 32 complete run IDs (101--132) each
  for tau=1000 and 10000.
- Outer uncertainty unit: complete run ID only.  Walkers and time points were
  not independently resampled.
- For every replicate, sampled run IDs were equally weighted into one MSD,
  then the unchanged historical estimator was applied once.
- Bootstrap: 10,000 replicates; `random.Random(20260903)`; percentiles use
  linear interpolation at `(n-1)*p`.
- Frozen intervals, in time steps: tau=1000: early [10,30], valley [40,100],
  late [1000,3000]; tau=10000: early [50,150], valley [200,500], late
  [10000,30000].  Each summary is the unweighted mean of valid alpha centers
  in its closed interval.
- The simultaneous lower bound at each tau subtracts the 97.5th percentile of
  the bootstrap maximum over its two signed contrast errors.

## Main numerical result

| tau_bond | alpha_early | alpha_valley | alpha_late | Delta_down (sim. 95% LCB) | Delta_up (sim. 95% LCB) | decision |
|---:|---:|---:|---:|---:|---:|---|
| 1000 | 0.43243 | 0.44490 | 0.90503 | -0.01247 (-0.09185) | 0.46013 (0.38075) | FAIL |
| 10000 | 0.32405 | 0.27378 | 0.86916 | 0.05027 (-0.03545) | 0.59538 (0.50966) | FAIL |

The overall frozen T014 decision is **FAIL**.  For tau=1000 the frozen
early-to-valley contrast is negative.  For tau=10000 the observed contrast is
positive but its simultaneous lower confidence bound crosses zero.  The
original-estimator curve minima are at t=38, alpha=0.36212 (tau=1000), and
t=302, alpha=0.24417 (tau=10000); these descriptive minima did not alter the
frozen intervals.  At t=100000, the alpha estimates are 1.03863 (95% pointwise
bootstrap band [0.97295, 1.10542]) and 0.97987 ([0.91521, 1.04857]),
respectively, consistent with late approach toward one within finite-run
uncertainty.

## Outputs and reproduction

```bash
python -m unittest experiments/T014_original_alpha_valley_validation/tests/test_original_alpha_validation.py -v
python experiments/T014_original_alpha_valley_validation/scripts/confirm_original_alpha.py experiments/T014_original_alpha_valley_validation
```

The first command verifies direct-call, bitwise synthetic equivalence and T011
sibling-path integrity.  The second reproduces the summary, 20,000
run-bootstrap contrast rows, 5,248 alpha/MSD curve rows, and the 600-dpi PNG.

| output | SHA-256 |
|---|---|
| `FROZEN_PACKET.json` | `35cf075fe2f4a796560bc2ff07a76d2796e51153637670aed5462d853cb1dc11` |
| `production/analysis/summary.json` | `adfa42d72738883ded152b1026364cbf403197f78511c929b6cf821d3c17d684` |
| `production/analysis/alpha_curves.csv` | `f227034e96a71c129bc6ac4712b38db0353740b075d94d43273372b2f14fd427` |
| `production/analysis/bootstrap_contrasts.csv` | `7a69a47795c80afd3b83e5957b39df52725db03b0daac3db6648ec00efb3707e` |

## Interpretation and limitations

The prespecified original-estimator valley is not statistically confirmed by
this run-ID-only, simultaneous test at both tau conditions.  This does not
redefine alpha, modify T013, invalidate the separate T010 closure, or support
any causal/escape mechanism claim.  No new trajectories were generated.  The
result is limited to the frozen T011 data, two conditions, and the exact
historical estimator/interval packet.
