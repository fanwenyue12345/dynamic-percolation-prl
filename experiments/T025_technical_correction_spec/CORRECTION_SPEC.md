# T025 separately versioned technical-correction specification

## Scope frozen before execution

This is a correction of two implementation defects identified in the
independent T025 review.  It preserves the original event definition,
exact-pre-mask matching, horizon, two occupancies, run IDs, supported masks,
no-fit central predictor, and physical hypothesis.  It introduces no new
simulation, parameter point, matching rule, fitted coefficient, mode/history
model, or physical input.

The resulting outputs must be stored under a new correction-specific results
path and labelled **corrected reanalysis of already inspected data**.  They
must not overwrite or change any original T025 artifact or hash.

## Frozen run sets and nested bootstrap

For each occupancy and each one of the existing 2,000 fixed-seed draws:

1. Resample with replacement the six development dynamic run IDs `301–306`.
   From that sampled multiset alone, recompute the equal-run development
   response `delta[m]` for every frozen supported mask `m`.
2. Independently resample with replacement the six held-out dynamic run IDs
   `307–312`.  From those sampled held-out event records and the draw-specific
   `delta[m]`, recompute each sampled run's `P[r] = sum_m pi[r,m] delta[m]`.
   The held-out event records do not alter `delta[m]`.
3. Independently resample with replacement the six static-reference run IDs
   `401–406`.
4. Compute, within the same draw, the dynamic-minus-static transport terms and
   the residuals after pairing the held-out dynamic sample's draw-specific
   predictions with its draw-specific response quantities.

The original invalid-draw rule is retained: a draw that cannot recompute any
required supported mask from its resampled development IDs is an **invalid
draw** and is excluded from the bootstrap residual summaries.  If **<1600
valid draws** remain from the 2,000 scheduled draws at either occupancy, the
correction-specific decision is **INCONCLUSIVE**, irrespective of the residual
values in the retained draws.  This is an uncertainty-propagation eligibility
rule, not a change to the supported-mask definition or the central predictor.

The random-number stream must produce three explicit index vectors per draw
(`development`, `heldout_dynamic`, `static`).  A provenance record must retain
the bootstrap seed, draw count, input IDs, source hashes, and a hash of the
correction specification.  No already averaged `P[r]`, `delta[m]`, or original
T025 bootstrap summary may be treated as fixed in this uncertainty calculation.

## Exact finite-record displacement-square reconstruction

For one run with vector velocities `v[t,w]`, let `N` be the number of recorded
velocity times, `H` the fixed horizon (`1 <= H <= N`), and
`W = N - H + 1` the number of displacement origins.  Define

```text
M_direct(H) = (1 / (W n_w))
              sum_{i=0}^{W-1} sum_w |sum_{a=0}^{H-1} v[i+a,w]|^2.
```

For `0 <= ell < H`, define the **window-matched finite-record pair mean**

```text
C_window(ell; H) = 1 / (W (H-ell) n_w)
                    sum_{i=0}^{W-1} sum_{a=0}^{H-ell-1} sum_w
                    v[i+a,w] dot v[i+a+ell,w].
```

Then the exact algebraic reconstruction is

```text
M_exact(H) = H C_window(0;H)
             + 2 sum_{ell=1}^{H-1} (H-ell) C_window(ell;H)
           = M_direct(H).
```

The equality follows by expanding every squared displacement using the same
`W` origins and exactly the same ordered within-window velocity pairs.  It is
not a stationary-correlation assertion.  In particular, the old estimator
that averages lag `ell` over all `N-ell` record-wide origins generally has
different weights and is only a stationary correlation estimate; giving every
lag a common index range without the `(H-ell)` within-window pair multiplicity
does not prove the finite-record identity.

The corrected implementation must calculate and retain both forms separately:

- `M_direct(H)` from displacement squares;
- `M_exact(H)` from the matched-window pair identity;
- `M_direct(H) - M_exact(H)` as a numerical/algebraic check, required to be
  zero to floating-point tolerance per run;
- the record-wide stationary correlation estimate only when explicitly labelled
  as a separate diagnostic, never substituted for `C_window` in the identity.

## Explicit transport accounting

For every occupancy, report these quantities separately at the existing
horizon:

1. instantaneous contribution `H * DeltaC_window(0;H)`;
2. signed return-correlation contribution
   `DeltaB = 2 sum_{ell=1}^{H-1} (H-ell) DeltaC_window(ell;H)`;
3. event prediction `P` produced from the unchanged original predictor;
4. residuals `DeltaB - P`, `DeltaM - P`, and, if presented as an auxiliary
   measured-input comparison only,
   `DeltaM - (H * DeltaC_window(0;H) + P)`.

The fourth quantity is explicitly auxiliary: adding measured instantaneous
motion to the original predictor must not be relabelled as the original
event-only prediction or used to change a conclusion silently.

## Required pre-execution gates

Before any correction-specific packet reducer may receive an execution flag:

1. `tests/test_t025_preexecution.py` passes on its synthetic fixtures;
2. every original T025 hash listed in `README.md` is verified read-only against
   the source record;
3. archive member allowlists are confirmed to contain only the originally
   authorised development, held-out dynamic, and static records;
4. the reducer refuses execution without a new explicit correction-specific
   authorization flag and refuses any pre-existing correction result path;
5. reviewer approval of this exact specification is recorded in the controller
   issue.

Until all gates pass, no corrected packet reduction, scientific classification,
or alteration of the original T025 artifacts is permitted.
