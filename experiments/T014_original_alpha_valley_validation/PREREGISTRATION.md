# T014 original-alpha validation preregistration

## Scientific question

Using the historical manuscript alpha estimator unchanged, does the alpha valley
remain resolved under a run-ID bootstrap of the independent T011 EMSD curves?

## Freeze order and provenance separation

This packet is the data-access boundary.  The estimator and four discovery
files are SHA-256 sealed in `FROZEN_PACKET.json`.  Discovery is restricted to
the aggregate historical curves introduced by commit `0b63d8e`; T011 direct
EMSD confirmation curves were added later by commit `536355b`.  T011 numerical
values must not be read by T014 code until this packet has been committed.

The exact estimator is
`reference_material/legacy_analysis/pbc_mc_bundle/scripts/alfa_localmc_pbc_cpp.py`
(SHA-256 `f929c50ecd253c8a8fd83474f6ad63bcc7c44b2d88bee108946bc82d474fd5ec`),
function `local_log_slope`, with its unchanged defaults: `WINDOW_DECADES=0.3`,
`MIN_POINTS=10`, and `SMOOTH_WINDOW=5`.  It first takes the log-log OLS slope
in each symmetric plus/minus-0.3-decade window with at least ten valid points,
then edge-pads and applies the five-point moving average.

## Frozen intervals

All endpoints are physical time in Monte Carlo steps, inclusive for the alpha
center time.  They were selected only from the sealed discovery curves using
the exact historical estimator.

| tau_bond | early reference | candidate valley | late recovery |
|---:|---:|---:|---:|
| 1000 | [10, 30] | [40, 100] | [1000, 3000] |
| 10000 | [50, 150] | [200, 500] | [10000, 30000] |

For each interval, its summary is the unweighted arithmetic mean of every
valid original-estimator alpha center in the closed interval.  No pointwise
minimum or alternative alpha definition is used.

## Confirmation analysis

Use only the 32 complete frozen T011 run IDs 101--132 for each tau condition,
with equal run weights.  A bootstrap replicate draws 32 complete IDs with
replacement, constructs the averaged MSD, and then calls the historical
estimator once on that averaged MSD.  Individual walkers and time points are
never resampled independently.

The bootstrap is fixed at 10,000 replicates with seed 20260903.  Percentiles
use linear interpolation at `(n-1)*p`.  For each tau, calculate
`Delta_down = alpha_early - alpha_valley` and
`Delta_up = alpha_late - alpha_valley`.  Construct one-sided simultaneous 95%
lower bounds over those two contrasts using the bootstrap max statistic.  A
condition passes only if both bounds are strictly above zero.  T014 passes only
if both tau conditions pass.

## Interpretation boundary

PASS means only that the observed valley is reproducible with the manuscript
estimator and is not attributable to finite-run uncertainty at this scope.  It
does not identify a physical mechanism.  T013 remains unchanged and retains
its separate, preregistered block-slope NO-GO conclusion.
