# T004 Fixed-Clock Density Control — Preregistration

## Scientific question

At a fixed bond-renewal clock, do independently measured fixed-probe
transition-kernel memory and parity-resolved walker return memory remain
rank-associated when bond occupancy probability is changed?

This is a control against the explanation in which T003's three-`tau_bond`
ordering arises solely because all observables inherit the imposed renewal time.
It is not a causal intervention on the structural observable, and cannot by
itself establish structural control of return memory, escape, topology-change
dynamics, or asymptotic diffusion.

## Frozen protocol

### Reference and new conditions

The fixed source is the T003 runner/reducer implementation at commit
`d5de2c521950ebb35c4d7c9d62d867cb7282cb72`, compiled against the audited model
source identity `6b4c7e050b01d8db95494e5811b66d2ad87b8414`. The existing T003
`p=0.38, tau_bond=50` reduced data and raw SHA256 provenance are reused
unchanged as the reference condition. T004 generates exactly eight new,
independent run IDs for each of:

| label | p | tau_bond | M | gamma | walkers | burn-in | record length | max lag |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| p032 | 0.32 | 50 | 100 | 1 | 64 | 512 | 1024 | 512 |
| p038_reference | 0.38 | 50 | 100 | 1 | 64 | 512 | 1024 | 512 |
| p044 | 0.44 | 50 | 100 | 1 | 64 | 512 | 1024 | 512 |

The new run IDs are `1` through `8`, each with the frozen T003 seed-hash
convention and `seed_base=7`. Distinct run IDs are the sole outer statistical
replicates; walkers and time origins are only within-run averages. The model
ordering remains renewal then walker move, with the degree-normalized local
transition rule and the `k=0` hold state unchanged.

### Frozen observables and null

The 100 fixed probes `(10a,10b)`, for `a,b=0,...,9`, and five-state kernel
`K_q(t)=(east,south,west,north,hold)` are exactly those of T003. For every
condition, use the same-run overlap `S_a(s)`, all-distinct-run matched null
`N(s)`, and normalized structural memory

```
Q(s) = [mean_a S_a(s) - N(s)] / [mean_a S_a(0) - N(0)].
```

At every bootstrap resample, recompute the null with resampled run-ID weights
over ordered distinct source/target pairs. The walker-independent structural
observable contains no walker coordinate or trajectory.

For each run, form the all-walker, all-time-origin velocity correlation
`C_a(s)`. Analyze even and odd parities separately using the identical
two-lag signed envelopes and persistence rules from T003. Do not pool parity,
fit a tail, or compute a Green--Kubo integral or diffusion coefficient.

Structural time `t_struct` is the first integer `s` at which `Q(s) <= exp(-1)`
and remains there for the following 16 lags. Even/odd return times are the
first allowed lags at which their envelopes are no greater than `exp(-1)` of
their own first envelope value and persist for the following eight allowed
lags. Every absent crossing by lag 512 is right-censored; no extrapolation is
permitted.

### Association criterion and interpretation

Set the deterministic density order to `(p032, p038_reference, p044)`. Let
`rank(x)` be the strict ordering of a three-element decay-time vector, with no
ties and no censored values. The observed fixed-clock association criterion is
met only if

```
rank(t_struct) = rank(t_ret,even) = rank(t_ret,odd).
```

For uncertainty, perform 2,000 nonparametric run-ID bootstrap resamples of
each density. In each bootstrap draw, use the T003 p=0.38 raw/reduced data and
the new p=0.32/p=0.44 data under independently drawn run-ID weights, recompute
the structural nulls, and retain the draw only when all three rank vectors are
strict and identical. The support fraction is the fraction of all valid joint
draws satisfying that condition.

The control **supports a fixed-clock association** only when every one of the
nine observed times is uncensored, the observed rank vectors are strictly
identical, and the support fraction is at least `0.80`. Any tie, censoring,
discordant rank, or support fraction below `0.80` is a **non-supporting control
outcome**. Neither outcome changes the analysis, parameters, observable, null,
bootstrap seed, or wording after raw data are generated.

Even a supporting result means only that this specified local structural-memory
measure and return-memory measures covary across these three fixed-clock
density conditions. It does not prove causation or quantitative prediction, and
does not establish an escape mechanism, topology-change dynamics, `D_infinity`,
or asymptotic diffusion. A non-supporting result is informative and will be
retained without repair.

### Provenance and execution safeguards

New raw directories are overwrite-protected. Each must contain `metadata.json`,
`probe_masks.bin`, `velocities.bin`, and a manifest entry listing local path,
file size, SHA256, parameters, seed, and run ID. Source identity, raw hashes,
metadata shape, and the frozen configuration are checked before reduction and
aggregation. The repository tracks only reduced curves, tables, tests,
configuration, and provenance hashes; raw records remain local.

## Planned outputs

T004 will add the unmodified audited runner/reducer source, configuration,
definition tests, reduction/aggregation scripts, raw manifests, processed
curves, a numerical report, and an independent-review handoff under
`experiments/T004_fixed_tau_density_control/`.
