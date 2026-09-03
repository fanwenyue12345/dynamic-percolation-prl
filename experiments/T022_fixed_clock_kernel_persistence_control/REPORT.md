# T022 fixed-clock kernel-persistence transport-release control

## Scientific question and hypothesis

At fixed `tau_bond=50`, the preregistered hypothesis was that the independent
fixed-probe structural time `t_struct(p)` anti-orders with the matched
frozen-to-dynamic finite transport release across `p=0.30,0.45`.

## Frozen method and parameters

Only the four frozen conditions were run: static and dynamic at each of
`p=0.30,0.45`, with run IDs 1--8, `M=100`, `gamma=1`, 64 walkers, 100 probes,
512 burn-in steps, 1024 recorded steps, and `H=256`. `t_struct` uses the
T003 all-distinct-run probe null; direct multi-origin MSD and velocity
correlations give `Delta M` and the finite Green--Kubo release `W`. The outer
uncertainty unit is run ID. The deterministic joint bootstrap used 2,000
resamples (seed `20260903`).

## Numerical result

| quantity | `p=0.30` | `p=0.45` |
|---|---:|---:|
| dynamic `t_struct` | 42 | 41 |
| `Delta M` | 14.9218 | 32.9880 |
| `W` | 14.7708 | 32.2627 |

The direct/Green--Kubo reconstruction z-scores are 1.014 (`p=0.30` static),
0.710 (`p=0.30` dynamic), 1.339 (`p=0.45` static), and 0.516 (`p=0.45`
dynamic); each meets the preregistered `|z| <= 2` validation.

The joint bootstrap anti-ordering fractions are 0.6395 for `Delta M` and
0.6395 for `W`. They are both strictly between the preregistered PASS threshold
0.80 and falsification threshold 0.20.

## Frozen decision and interpretation

**OUTCOME: INCONCLUSIVE.** The reconstruction control passes, and the observed
signs have the hypothesized anti-ordering, but neither joint bootstrap fraction
reaches 0.80. This fixed-clock control therefore neither establishes the
proposed structural-to-transport predictive bridge nor falsifies it under the
predeclared `<=0.20` rule. No additional parameter points, diagnostics, fits,
or follow-on tests were added.

## Provenance and reproduction

The 32 raw records are retained under `data/production_raw/` and are
overwrite-protected by `run_production.sh`. Their metadata and raw SHA-256
records are committed in `data/processed/provenance.json`. Reproduce the sole
packet from a clean task data directory with:

```
bash experiments/T022_fixed_clock_kernel_persistence_control/run_production.sh
```

## Limitations

This is a finite-horizon, finite-size, two-occupancy control with eight
independent run IDs per condition. The frozen result does not establish a
unique causal mechanism, long-time diffusion, or a result outside the two
specified occupancies.
