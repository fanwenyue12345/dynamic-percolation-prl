# T006 M200 two-timescale hold-out — preregistration

## Scientific question

At production size `M=200`, can a frozen-geometry exploration time and an
independently measured renewal-memory time quantitatively predict held-out
parity-resolved return-memory times at `tau_bond=200`, more successfully than
an equal-parameter common-renewal-clock null?

## Frozen inputs and held-out records

The two audited densities are retained: `p=0.38` and `p=0.50`.  Existing T005
M200 `tau_bond=100` reduced records are the training set only.  They freeze
the decay-time estimator and the dimensionless model couplings.  They are not
combined with, or refit to, the newly generated `tau_bond=200` records.

For each density, the independent static geometry input has eight frozen
network runs.  The exact static recorder uses the audited T005 lattice and
walker kernels but omits every bond-renewal event.  The static parity-return
times therefore measure confined exploration in a sampled frozen percolation
geometry.  The new held-out dynamic condition has eight independently seeded
M200 `tau_bond=200` runs.  Static and held-out records use 8,000 burn-in and
8,000 recorded steps; `max_lag=2,000` and 128 evenly spaced origins per lag.

## Observables

The T003/T005 estimators are retained without change: the fixed-probe,
degree-normalized kernel persistence `Q_structural(s)` uses an all-distinct-run
matched null, and `R_even(s)` / `R_odd(s)` are the separate signed two-lag
velocity-return envelopes.  The threshold times are the first persistent
crossings: 16 following lags below `e^-1` for structural memory and eight
following same-parity samples below `e^-1` times the first envelope value for
return memory.  A missing crossing is right-censored.

Let `t_static,q(p)` be the static parity-return time, `t_struct(p,tau)` the
dynamic structural time, and `t_ret,q(p,tau)` the dynamic parity-return time,
where `q` is even or odd.  The two-timescale prediction is the additive-rate
closure

```text
1 / t_ret,q(p,tau) = 1 / t_static,q(p) + a_q(p) / t_struct(p,tau).
```

For each `(p,q)`, the nonnegative dimensionless coupling is frozen solely from
T005 M200 `tau=100`:

```text
a_q(p) = t_struct(p,100) [1/t_ret,q(p,100) - 1/t_static,q(p)].
```

It is then inserted unchanged with the measured held-out structural time to
predict `t_ret,q(p,200)`.  A nonpositive observed coupling is a preregistered
primary-model failure, rather than being clipped or refit.

The equal-parameter common-clock null has the same one calibrated coupling per
`(p,q)` but omits the static term:

```text
t_ret,q,null(p,200) = t_ret,q(p,100) t_struct(p,200) / t_struct(p,100).
```

Thus both models use the same T005 training outcome and the same held-out
structural time; only the primary model contains an independently generated
frozen-geometry input.

## Independent-run uncertainty and decision

Run ID is the only outer uncertainty unit.  For 2,000 bootstrap draws,
static, training, and held-out cohorts are resampled independently by run ID.
Every draw recalculates threshold times, the trained coupling, both predictions,
and observed-minus-predicted residuals.  Any censored input or nonpositive
primary coupling makes that draw unavailable; any such observed metric fails
the primary test.

The two-timescale route is a **PASS** only if all four `(p,q)` primary
residual 95% intervals contain zero with all 2,000 draws valid, and at least
three metrics, including at least one parity at each density, satisfy
`P(|residual_primary| < |residual_null|) >= 0.80`.  Otherwise it is a **FAIL**.
This binary rule is fixed before static or held-out trajectory generation.

## Scope and provenance

This is a finite-horizon prediction of parity-resolved return-memory threshold
times.  It does not establish topology change, successful escape, a diffusion
coefficient, or asymptotic transport.  Raw files are overwrite-protected and
Git-ignored; `data/processed/provenance.json` records metadata, byte counts,
SHA-256 identities, source pins, and the exact T005 training-table hashes.

## Reproduction

```bash
python3 -m unittest experiments/T006_m200_two_timescale_holdout/tests/test_t006_analysis.py -v
python3 experiments/T006_m200_two_timescale_holdout/run_holdout.py
```
