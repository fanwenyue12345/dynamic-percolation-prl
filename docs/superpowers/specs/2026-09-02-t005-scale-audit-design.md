# T005 fixed-probe scale-audit design

## Decision addressed

This preregistered, bounded external-validity audit determines whether the
finite-horizon fixed-probe structural-memory and parity-resolved return-memory
measurements materially depend on using `M=100` rather than the manuscript
production size `M=200`.  It does not alter or repair T004's frozen temporal-
surrogate criterion, nor test whether the fixed-probe predictor is restored.

## Fixed design

The four conditions are the Cartesian product of `M=(100,200)` and
`p=(0.38,0.50)`, at fixed local renewal dynamics `tau_bond=100`, `gamma=1`,
64 walkers, and eight independent run IDs.  `p=0.50` is the square-lattice
bond-percolation critical point and is already a manuscript density; it is the
specified near-critical external-validity condition.  The `M=100` record
length is 2000 and the `M=200` record length is 4000, with `max_lag=1000` in
both cases.  The burn-ins are respectively 2000 and 4000 steps.

Every integer lag is retained. For a bounded M=200 reduction, each lag's
within-run mean uses 128 deterministic evenly spaced time origins (or all
available origins when fewer); every probe and run pair uses that same origin
set. This sampling choice is fixed before trajectories.

The burn-ins are 20 and 40 bond-renewal times, respectively, and at least two
times the full correlation horizon.  They are intended to stationarize the
local renewal/probe and local walker-return observables; they do not claim
full exploration of a critical spanning cluster. The stated scope is therefore
stationary local correlations, rather than an unmeasured global traversal time.

## Measurements and decision rule

The exact T003 fixed-probe five-component degree-normalized kernel, matched
all-distinct-run null, parity-separated two-lag return envelopes, persistence
rules, and right-censoring are retained.  Run ID is the only outer uncertainty
unit.  For each `(M,p)`, 500 nonparametric run-ID bootstrap resamples will
recompute the structural null and yield full-curve percentile bands and decay
time distributions.

For each `p` and each metric (`Q_structural`, even return envelope, odd return
envelope), define the size discrepancy at each lag as the absolute difference
between the `M=100` and `M=200` condition means.  A metric is **curve-agreeing**
when at least 90% of lags through 1000 have overlapping run-level 95% bootstrap
intervals and no persistent block of 16 structural or 8 same-parity return
lags has non-overlap.  A density is **size-agreeing** only when all three
metrics agree and every pairwise decay-time difference has a 95% bootstrap
interval containing zero, with neither condition censored.  Otherwise that
density is **size-disagreeing**.  This rule decides computational branch use,
not predictor validity.

If both densities size-agree, retain `M=100` for inexpensive model development
and require `M=200` confirmation for manuscript claims.  If either density
size-disagrees, use `M=200` for all subsequent scientific tests.  In both
branches, T004 remains an accepted within-scope negative result and neither
outcome licenses a fixed-probe-predictor claim.

## Provenance boundary

Every raw run records the source identity, deterministic seed, parameters, and
exact raw byte counts.  Processed provenance will contain SHA-256 checksums of
metadata and raw probe/velocity streams, plus frozen recorder/config checksums
and the reduced-data checksum.  Raw binaries remain Git-ignored, so a
byte-level audit requires separately supplied raw directories; versioned code
and processed data support deterministic regeneration and analysis audit.
