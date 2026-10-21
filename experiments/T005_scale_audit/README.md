# T005 bounded fixed-probe scale audit — preregistration

## Scientific question

At unchanged local bond-renewal time `tau_bond=100`, do the complete fixed-probe
structural-memory and parity-resolved return-memory curves agree between
`M=100` and manuscript-production `M=200`?

## Fixed conditions

The audit has eight independent run IDs for each of `(M,p) = (100,0.38),
(200,0.38), (100,0.50), (200,0.50)`.  `p=0.50` is the square-lattice bond
critical point and an existing manuscript density, so it is the explicitly
chosen near-critical condition.  All conditions retain `tau_bond=100`,
`gamma=1`, 64 walkers, and fixed probes every 10 lattice sites.  The M=100
and M=200 records have 2000 and 4000 steps respectively; both use
`max_lag=1000`.

Every integer lag is retained. To keep the audit bounded at the prescribed
M=200, 4000-step horizon, each lag's within-run time average uses 128
deterministic, evenly spaced origins (or all origins if fewer); the same
origins are used for every fixed probe and every run pair. This changes neither
the kernel nor the run-level uncertainty unit and is frozen before trajectories.

## Burn-in and stationarity scope

Burn-ins are 2000 (M=100) and 4000 (M=200) steps: 20 and 40 renewal times,
and at least twice the correlation horizon.  They target stationarity of local
probe memory and local walker return, not complete exploration of a critical
cluster. The stated scope therefore concerns stationary local correlations,
not global cluster traversal.

## Frozen observables, censoring, and decision rule

T003's degree-normalized five-component fixed-probe kernel, independently
sampled matched all-distinct-run null, parity-separated two-lag return
envelopes, and persistence thresholds are used unchanged.  A structural
crossing needs 16 following lags at or below `e^-1`; an even/odd return
crossing needs eight same-parity following samples at or below its first
envelope value times `e^-1`.  A missing crossing is right-censored.

Run ID is the sole outer uncertainty unit.  Each 500-draw bootstrap recomputes
the structural matched null.  For each density and metric, size agreement
requires 95% interval overlap at at least 90% of lags through 1000, no
persistent non-overlap block (16 structural or 8 same-parity return lags), and
a 95% bootstrap interval for the M100-minus-M200 decay-time difference that
contains zero without censoring.  Both densities must agree to retain M100 for
inexpensive model development; otherwise use M200 for all subsequent tests.
M200 is required for final manuscript confirmation in either branch.

This scale decision neither repairs nor changes T004's accepted within-scope
negative result.  Neither branch establishes that fixed-probe memory predicts
transport.

## Raw-data provenance boundary

Raw binaries are Git-ignored and will be checksum-recorded with metadata,
source/config identity, and byte layout.  Their direct byte-level audit needs
the raw directories; versioned code and processed tables support regeneration
and analysis audit.
