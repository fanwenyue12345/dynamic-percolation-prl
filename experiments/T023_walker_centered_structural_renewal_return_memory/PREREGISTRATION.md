# T023 — Walker-Centred Structural-Renewal / Return-Memory Discrimination

## Status and scope lock

This preregistration was frozen after the read-only Stage-A audit established
that T010, T022, and D001 records cannot reconstruct a same-step walker-centred
kernel-change label. T022 remains permanently **INCONCLUSIVE** under its own
criteria and is not reused, extended, reanalysed, or reinterpreted here.

T023 is the sole authorised new scientific gate. It tests one event-defined
mechanism; it is neither a transfer-kernel fit nor a parameter scan. No
manuscript change, extra occupancy, extra renewal time, alpha analysis,
escape-law analysis, flexible lag kernel, or T022 replication is in scope.

## Hypothesis and alternative

**Primary hypothesis.** A renewal step that changes the tagged walker's
one-step transition kernel weakens the subsequent negative return-memory budget
more than an attempted renewal that leaves that same local kernel unchanged.

**Null / live alternative.** The release is unrelated to the walker-centred
kernel change. Generic renewal attempts, conditional on the same pre-renewal
local kernel, give the same subsequent return-memory budget.

The event is defined solely from the tagged walker's periodic position, the
network state, and the renewal step. No displacement, velocity correlation, or
future path contributes to its definition.

## Frozen simulator and sampling design

- Dynamic square lattice only: \(M=100\), \(\gamma=1\),
  \(\tau_{\rm bond}=50\).
- The only occupancies are \(p=0.30\) and \(p=0.45\).
- Eight independent production run IDs, `1--8`, are retained at each
  occupancy. A run ID is the outer uncertainty unit; walkers and windows
  inside a run are not independent replicates.
- Each run uses 64 deterministically selected tagged walkers, a 512-step
  unrecorded burn-in, and a 1024-step recorded window. The production future
  horizon is \(H=256\), so only record times with \(t+H\leq1024\) enter an
  event response.
- The sole excluded technical preflight uses run ID `0`, once at each
  occupancy, with the same burn-in and record length. It may examine schema,
  file integrity, and event/control counts only; it must not calculate or
  inspect a return budget, displacement response, correlation curve, or any
  scientific acceptance statistic.

No additional \(p\), \(\tau_{\rm bond}\), model, walker rule, run ID, or
horizon is permitted. If either preflight lacks both event kinds, production
does not start and the result returns as a technical nonviability report.

## Passive event recorder and source-invariance contract

For every recorded walker and time step, the recorder shall write:

1. periodic `x_pre,y_pre` and the four-bit `mask_before` immediately before
   renewal;
2. `renewal_attempts_t`, then `mask_after` at that same `x_pre,y_pre`
   immediately after the unchanged renewal and before the unchanged walker
   update;
3. the existing contiguous one-step post-walker velocity `(dx,dy)`.

Bit ordering is frozen as `east=1`, `south=2`, `west=4`, `north=8`; it fully
specifies the degree-normalized one-step transition kernel at the tagged
location. The raw metadata must include source identifier, schema version,
parameters, run ID, seed, record bounds, tagged walker IDs, and the declared
order `mask_before; bond_renewal; mask_after; walker_update; velocity_write`.

The recorder is passive: it makes no RNG or distribution calls and changes no
bond-renewal or walker-update ordering. Before any preflight, the D001 dynamic
regression at `M=10`, `p=0.38`, `tau=100`, `gamma=1`, run 1, 12 steps, and 8
walkers must show an exact byte-for-byte legacy-output match between the
validated reference and recorder-enabled executable; the new event schema must
be checked separately. The existing static regression must also pass with zero
renewal attempts and zero mask changes. The complete
`bash simulation/dynamic_pbc/tests/run_tests.sh` suite is mandatory.

## Primary event and matched control

For tagged walker \(a\) at record time \(t\), define

\[
 E_{a,t}=1\quad\Longleftrightarrow\quad
 \mathrm{mask\_before}_{a,t}\ne\mathrm{mask\_after}_{a,t}.
\]

The sole control is

\[
 U_{a,t}=1\quad\Longleftrightarrow\quad
 \mathrm{renewal\_attempts}_t>0\ \text{and}\
 \mathrm{mask\_before}_{a,t}=\mathrm{mask\_after}_{a,t}.
\]

Both classes are restricted to `t+H <= record_length`. Within each run and
occupancy, each event is matched only to controls with the identical
`mask_before` value. This exact pre-event-mask stratum is the single frozen
local-state confound control; no post-outcome matching alternative is allowed.
An event stratum without any eligible unchanged-kernel control is omitted from
both the event and its matched-control contribution. A run is eligible only if
at least one matched event/control stratum remains. Event selection and
eligibility therefore use no future velocity or displacement.

## Primary and secondary responses

The primary event-level response is the subsequent negative return-memory
budget

\[
 B_{a,t}(H)=2\sum_{k=1}^{H-1}(H-k)\,
 \mathbf v_{a,t}\!\cdot\!\mathbf v_{a,t+k}.
\]

For each eligible run, form the mean of \(B\) over matched events and a
stratum-weighted mean over controls, weighting each control stratum by the
number of retained events in that stratum. The run-level primary contrast is

\[
 \Delta B_r=\overline B_{E,r}-\overline B_{U,r}.
\]

The predicted direction is \(\Delta B_r>0\): changed kernels release a less
negative future return-memory budget. The direct secondary cross-check is the
same matched-class contrast in
\(R_{a,t}(H)=|\sum_{j=0}^{H-1}\mathbf v_{a,t+j}|^2\). It is reported but
does not determine PASS or FAIL.

Separately, each occupancy's aggregate stationary velocity correlation and
direct multiple-origin MSD at \(H=256\) must obey the finite Green--Kubo
reconstruction rule used in T002/T022. This validates the velocity record, not
the structural event definition.

## Frozen uncertainty and decision rule

For each occupancy, require at least six eligible independent production run
IDs. Resample those eligible run-level \(\Delta B_r\) values with replacement,
2,000 times, seed `20260904`. In each joint draw, calculate the two occupancy
means. Let \(f_+\) be the fraction of draws in which both means are strictly
positive.

The prespecified disposition is:

1. **PASS** requires all of: both occupancy Green--Kubo/direct reconstruction
   z-scores satisfy \(|z|\leq2\); at least six eligible runs at each
   occupancy; and \(f_+\geq0.80\). This establishes a finite-horizon,
   walker-centred association between a local renewal-induced kernel change and
   release of negative return memory. It does not establish a full
   \(Q_{\rm tr}\) closure, \(D_\infty\), or unique causality.
2. **FAIL** applies if all technical checks pass and \(f_+\leq0.20\). It
   falsifies this one-step walker-centred kernel-change predictor for this
   bounded control; no flexible repair is authorised.
3. **INCONCLUSIVE** applies to every other outcome, including insufficient
   event/control support, fewer than six eligible runs, failed reconstruction,
   or \(0.20<f_+<0.80\). It authorises no automatic added point or rerun and
   returns to a human decision gate.

## Required immutable outputs

Before any preflight or production trajectories, commit this file, the
recorder schema contract, deterministic reducer/bootstrap code, and focused
tests. Production retains raw event records, velocities, metadata, hashes, and
provenance. The final packet may report only the preregistered counts,
reconstruction checks, \(\Delta B\), bootstrap fraction, secondary direct
response, and frozen disposition.
