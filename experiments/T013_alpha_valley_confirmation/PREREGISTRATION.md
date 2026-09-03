# T013 alpha-valley confirmation preregistration

**Freeze timestamp:** 2026-09-03 Asia/Shanghai
**Status:** FROZEN — implementation and synthetic tests only. No physical T011
curve has been parsed or analysed by T013 at this freeze.

## Question and source boundary

The question is restricted to whether the existing independent T011 direct-EMSD
records support a sustained decrease followed by recovery of the local
logarithmic MSD slope. T013 uses only the 64 frozen T011 raw EMSD files for
`M=200`, `p=0.38`, `gamma=1`, horizon `100000`, run IDs `101--132`, and
`tau_bond=(1000,10000)`. A run ID, not a walker or a time point, is the sole
resampling unit. T013 creates no trajectory, modifies no raw file, and does
not use T010 values or any precomputed alpha curve.

Before parsing one numeric curve row, `scripts/confirm_alpha_valley.py` must
verify the SHA-256 of this frozen T011 preregistration, its production
provenance, `raw_sha256.txt`, every listed raw file, and the exact 64-path set.
A missing, duplicate, modified, wrong-run-ID, or wrong-provenance input is an
integrity NO-GO.

## Frozen estimator and intervals

For each tau and run, let `M_r(t)` be its single-origin EMSD (already averaged
over the 64 walkers). Form the equal-run mean
`Mbar(t)=sum_r M_r(t)/32`. The decision estimator is the unweighted OLS slope
of `log Mbar(t)` on `log t` in the eight open renewal-scaled blocks with
`u=t/tau` edges

`(0.05, 0.10, 0.20, 0.40, 0.80, 1.60, 3.20, 6.40, 10.0)`.

Each block must contain at least nine positive common sample times. No
adjacent-point logarithmic derivative, post-hoc smoothing change, or
outcome-selected time interval is a decision estimator.

## Frozen uncertainty and simultaneous decision

Generate exactly 10,000 complete-run bootstrap draws with
`random.Random(20260903)`; each draw has 32 run IDs sampled with replacement
and applies one selected complete curve at every time. The implementation
performs the numeric reduction in NumPy batches of 128 draws; this changes no
draw and is an efficiency requirement, not an estimator choice. Percentiles
use the linear order statistic at `(n-1)p`.

For each valley index `j in {3,4,5,6}`, evaluate the four contrasts
`a[j-2]-a[j-1]`, `a[j-1]-a[j]`, `a[j+1]-a[j]`, and `a[j+2]-a[j+1]`: all 16
contrasts are simultaneous. Let `q` be the 97.5th percentile of the bootstrap
maximum `max_k(c_k-c_k_boot)`. Every simultaneous one-sided lower bound is
`L_k=c_k-q`.

A tau condition passes only if one preregistered `j` has all four of its lower
bounds at least `delta=0.10`: two resolved decreases followed by two resolved
increases. The overall T013 result is PASS only when **both** tau values pass;
otherwise it is NO-GO for this alpha diagnostic. It does not establish an
episode mechanism, causal explanation, long-time diffusion law, or generality.

## Authorized execution

After independent review of this freeze, execute only:

```bash
python3 scripts/confirm_alpha_valley.py ../T011_alpha_resolution_protocol \
  --execute-physical --output production/analysis/t013_decision.json
```

The command does not run a simulator. The output path is new T013 analysis
space; it must never be an existing T010/T011 artifact.
