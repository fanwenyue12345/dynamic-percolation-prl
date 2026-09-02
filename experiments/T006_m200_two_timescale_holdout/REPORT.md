# T006 M200 two-timescale hold-out — completed report

## Scientific question and frozen test

At `M=200`, can a frozen-geometry parity-return time and a dynamic structural-memory time predict independently generated `tau_bond=200` parity-return times more successfully than an equal-parameter common-clock null? Existing T005 M200 `tau=100` data freeze the coupling only. Each static and held-out `(p=0.38,0.50)` cohort has eight runs, 8,000 burn-in steps, 8,000 recorded steps, and `max_lag=2000`.

The primary closure and null were frozen before generation:

```text
1/t_ret,q = 1/t_static,q + a_q/t_struct
a_q = t_struct,100 (1/t_ret,q,100 - 1/t_static,q)
t_ret,q,null(200) = t_ret,q,100 t_struct,200 / t_struct,100
```

The primary test passes only if all four observed-minus-predicted 95% bootstrap intervals contain zero with 2,000 valid independent-run draws, and if it beats the null with probability at least 0.80 in at least three metrics and at least once per density. Censoring or a nonpositive coupling fails a metric.

## Result: FAIL

The `tau=200` threshold times are finite: `(165,68,27)` at `p=0.38` and `(163,42,7)` at `p=0.50`, ordered as structural/even/odd. But static return-time inputs are right-censored for `p=0.38` even and odd, and `p=0.50` even. The primary coupling cannot therefore be calibrated for three metrics.

For the sole uncensored metric, `p=0.50` odd parity: static return time is 11; training structural/return times are 82/7; held-out structural/observed return times are 163/7. The primary prediction is 8.544 (95% [7.863, 9.882]) and its residual interval is [-2.882, -0.857], which excludes zero. The common-clock residual is still worse, [-7.259, -6.659], but this does not rescue the primary PASS rule.

## Interpretation and limits

The specified scalar additive-rate closure is falsified at this finite horizon. This does not show that static geometry and renewal are irrelevant, nor does it establish topology change, escape, diffusion, or asymptotic transport. The right-censored static return times show that this threshold statistic cannot be used as the required finite scalar exploration clock here.

The raw cohort is overwrite-protected and Git-ignored. Versioned tables contain complete observed curves, prediction draws, and provenance hashes. After raw generation, a `p=0.50` configuration-key defect and unnecessary bootstrap-curve memory retention were corrected with a regression test; neither raw data nor the formula, cohorts, 2,000-draw count, censoring rule, or PASS/FAIL criterion changed.

## Reproduction

```bash
python3 -m unittest experiments/T006_m200_two_timescale_holdout/tests/test_t006_analysis.py -v
python3 experiments/T006_m200_two_timescale_holdout/run_holdout.py
```
