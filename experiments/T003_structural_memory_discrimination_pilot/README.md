# T003 Structural-Memory Discrimination Pilot — Preregistration

## Scientific question

Does an independently measured memory of the local, degree-normalized
transition kernel at *fixed spatial probes* predict the loss of the walker's
parity-resolved return correlations as bond renewal is accelerated?

This is a Gate-2 discrimination test.  It is not a measurement of an escape
time or a long-time diffusion coefficient, and it does not use a fitted
diffusion coefficient.

## Frozen protocol (committed before any T003 trajectory is generated)

### Model and source provenance

The model is the repository's dynamic-PBC local-MC bond percolation walker:
`simulation/dynamic_pbc/main_localmc_pbc_t002.cpp`, evaluated at source commit
`6b4c7e050b01d8db95494e5811b66d2ad87b8414`.  A T003-specific, auditable
runner implements the same update ordering: bond renewal, then walker move.
It uses a `100 x 100` periodic square lattice, `p=0.38`, `gamma=1`, 64 walkers,
and the simulator's deterministic seed-hash convention.  The probe observable
is independent of walker positions and trajectories.

The three primary conditions are `tau_bond = 10, 50, 100`.  There are eight
independent run IDs in every condition, with a 512-step burn-in, a contiguous
1024-step analysis window, and maximum lag 512.  The projected computation is
under 0.1 GB of raw data and well below six CPU hours; no escalation is needed.
The exact-static condition is a diagnostic control only and is not part of the
three-condition ordering criterion.

### Structural observable: fixed-probe local transition-kernel overlap

At the 100 fixed probes `(10a,10b)` for `a,b=0,...,9`, define a five-state
one-step kernel `K_q(t)` (east, south, west, north, hold).  For an open-neighbour
degree `k_q(t)>0`, every open cardinal direction receives probability `1/k_q(t)`
and all other components, including hold, are zero.  If `k_q(t)=0`, the hold
component is one.  Thus the observable contains the physical, local walker
transition rule but contains no walker sample.

For run `a`, the same-run structural overlap is

```
S_a(s) = mean_{q,t} K_q^a(t) . K_q^a(t+s),  0 <= s <= 512.
```

The renewal-matched structural null uses the identical probes and time pairs,
but kernels from all *different* run IDs `b != a` in the same renewal condition:

```
N(s) = mean_{a != b,q,t} K_q^a(t) . K_q^b(t+s).
Q(s) = [mean_a S_a(s) - N(s)] / [mean_a S_a(0) - N(0)].
```

The cross-run null preserves the stationary marginal kernel distribution,
lattice size, `p`, renewal rule, lag/time sampling, and probe locations while
removing temporal structural memory.  It is the only structural null used for
the primary comparison.

Define the structural decay time `t_struct` as the smallest integer lag at
which `Q(s) <= exp(-1)` and remains at or below that threshold for the next
16 lags.  If no such lag occurs before 512, the result is right-censored and
the primary acceptance criterion fails rather than extrapolating it.

### Return-correlation statistic

For each run, use every walker and every valid time origin only to form that
run's velocity correlation

```
C_a(s) = mean_{walker,t} v(t) . v(t+s).
```

The lattice is bipartite, so return correlations are never pooled across
parity.  Define separate, two-lag-smoothed signed envelopes

```
R_even(s) = mean[C(s), C(s+2)] / C(0),       s = 2,4,...
R_odd(s)  = -mean[C(s), C(s+2)] / C(0),      s = 1,3,... .
```

For each parity, `t_ret,parity` is the first allowed lag for which the
condition mean envelope is no greater than `exp(-1)` of that parity's first
envelope value and remains so for the next eight allowed lags.  Absence of a
crossing by lag 512 is right-censored.  No parity average, tail fit, Green--Kubo
integral, or diffusion coefficient is used in this test.

### Uncertainty and decision rule

The *run ID* is the sole outer uncertainty unit.  Walkers and time origins are
averaged within a run; they are not additional replicates.  For each condition,
use 2,000 nonparametric bootstrap resamples of the eight run IDs.  In every
resample, recompute both same-run overlaps and the all-distinct-run null; no
fixed-null shortcut is allowed.  Report percentile 95% intervals.

**Pre-registered prediction:** the structural decay ordering should predict
the return-memory ordering:

```
t_struct(10) < t_struct(50) < t_struct(100)
and
t_ret,even(10) < t_ret,even(50) < t_ret,even(100)
and
t_ret,odd(10) < t_ret,odd(50) < t_ret,odd(100).
```

The pilot passes its narrow Gate-2 criterion only if (i) all nine decay times
are uncensored, (ii) all three strict orderings above hold in the observed
data, and (iii) at least 80% of independent-run bootstrap resamples retain all
three orderings.  Otherwise it reports an inconclusive/failed discrimination
without mechanism, escape, or asymptotic-transport claims.

## Raw-data safeguards

Raw T003 records live in `data/raw/`, which is ignored by Git.  The runner
refuses to overwrite any existing raw run directory.  Each raw run receives a
metadata file and SHA256 manifest.  Versioned processed data retain only
per-run correlation/overlap curves, the configuration, provenance manifest,
and summary tables.  `run_pilot.sh` validates source identity and raw checksums
before analysis.

## Planned outputs and reproduction

The runner, analysis code, unit tests, frozen `config.json`, raw manifests,
processed tables, a report, and an independent-review handoff will be stored
in this directory.  After implementation, reproduce from repository root with:

```
bash experiments/T003_structural_memory_discrimination_pilot/run_pilot.sh
```

## Scope limitations

T002's finite-time Green--Kubo result is a pipeline control only.  This pilot
neither re-fits nor estimates `D_infinity`; it cannot establish escape,
topology change, or a complete structural-memory mechanism.  The finite
`M=100`, 512-lag horizon, eight-run outer sample, chosen probe grid, and
specific local kernel are deliberate limitations of this smallest pilot.
