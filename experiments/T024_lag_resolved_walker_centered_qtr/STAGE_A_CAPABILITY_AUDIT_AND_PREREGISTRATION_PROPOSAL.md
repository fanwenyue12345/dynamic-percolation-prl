# T024 Stage-A capability audit and reviewer-facing preregistration proposal

## Status and scope

This is a design proposal, not an authorised production protocol. It was written
from the frozen T023 schema, runner, and immutable archive layout only. No new
structural or transport statistic was calculated, no trajectory was run, and no
T023 outcome was used to select the definition below. Reviewer approval is
required before any recorder change, technical preflight, production, or
response unblinding.

T023 remains frozen and is not a T024 development or validation set.

## Stage-A finding: existing T023 records do not suffice

Each T023 event record holds `(x_pre, y_pre, mask_before,
renewal_attempts_t, mask_after)` only for the tagged walker's current location
at that same pre-move step. The packet has 16 dynamic record directories (two
occupancies by eight run IDs), each containing that event stream and a velocity
stream.

The proposed lagged quantity needs the local transition kernel at the *same
walker-centred origin* at later lags. T023 cannot recover it: after time \(t\),
it records a mask at the walker's later position, not at \((x_{a,t},y_{a,t})\).
Selecting only accidental revisits would condition on the transport trajectory
and would not supply the required unconditional structural observable.

T023 also lacks (i) an independently recorded static/frozen reference ensemble
for \(C_{\rm fr}\), and (ii) a genuinely uninspected dynamic run-level holdout:
all T023 dynamic run IDs belong to its completed, reviewed frozen packet.
Splitting them retrospectively would not create a holdout. Therefore the answer
to the capability question is **no**.

## Proposed structural-only definition

For tagged walker \(a\), origin time \(t\), and cardinal direction \(d\), let
\(P_{a,t}^{(0)}(d)\) be the degree-normalized one-step transition probability
at the walker’s pre-move site immediately after the chosen initial structural
phase. Let \(P_{a,t}^{(\ell)}(d)\) be the same site's probability at the same
fixed periodic coordinate after the identical phase at lag \(\ell\), regardless
of where the walker has moved. A zero-degree site is represented by a fifth
`stay` state with probability one; otherwise its four directional probabilities
are the 4-bit open-neighbour mask divided by its degree.

Define the origin/lag structural overlap

\[
q_{a,t}(\ell)=
\frac{\sum_d P_{a,t}^{(0)}(d)P_{a,t}^{(\ell)}(d)}
     {\sum_d [P_{a,t}^{(0)}(d)]^2},\qquad q_{a,t}(0)=1,
\]

and the dynamic run-level predictor input

\[
Q_{{\rm tr},r}(\ell)=\langle q_{a,t}(\ell)\rangle_{a,t:\,t+\ell\leq L}.
\]

The average uses all recorder-defined tag/origin pairs, with no selection by
velocity, displacement, return, later walker position, correlation, or MSD.
The stored fields and the reducer that produces \(Q_{\rm tr}\) must be
structurally isolated from the velocity/response reader. This is a
walker-centred *origin* observable, not a fixed-probe average and not a
post-selected revisit statistic.

## Exact proposed data contract

For every new dynamic run, tagged walker, and eligible origin step, record in a
separate structural payload:

1. `origin_time`, periodic `origin_x,origin_y`, and the phase-labelled initial
   4-bit mask at that coordinate;
2. the phase-labelled 4-bit mask at that same fixed coordinate for every lag
   \(\ell=0,\ldots,H-1\); and
3. metadata: `run_id`, independent seed, `M`, `p`, `gamma`, `tau_bond`,
   burn-in, record length, horizon, tagged walker IDs, record layout/version,
   source identifier, raw hashes, and the exact update/observation order.

The masks must be sampled before a walker move at a single frozen renewal
phase, e.g. `bond_renewal; fixed-origin mask observation; walker_update`. The
recorder must make no random-number or distribution call, preserve all existing
renewal/walker order, and pass a byte-identical D001 legacy-output invariance
test plus schema/hash tests before any production data exist.

For response construction only, retain contiguous tagged-walker velocities in a
separate payload with the same provenance. The structural reducer must neither
open nor depend on that payload. Each matching frozen-network reference run
needs the same \(M,p,\gamma\), burn-in, record length, tagged-walker count, and
velocity schema; it need not carry dynamic lag masks.

The proposed bounded packet holds T023’s physical settings fixed:
\(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\), \(p\in\{0.30,0.45\}\),
record length \(L=1024\), and \(H=256\). It requires, at each occupancy, 12 new
independent dynamic run IDs (six development and six held-out) and six new
independent frozen-reference run IDs. These IDs/seeds must be disjoint from
T023 and from one another. This is a proposed bounded design; it is not
authorisation to collect the packet.

## Frozen predictor and response map

The following map is proposed before response access; it has no fitted
amplitude, intercept, lag shift, smoothing choice, or outcome-derived
structural definition:

\[
\widehat C_{{\rm dyn},r}(\ell)
=Q_{{\rm tr},r}(\ell)\,\overline C_{\rm fr}^{\rm dev}(\ell),
\qquad 0\leq\ell<H,
\]

where \(\overline C_{\rm fr}^{\rm dev}\) is the mean stationary velocity
correlation from the six independent frozen-reference runs at the matching
occupancy. The predictor consumes only the held-out run’s structural payload
and the already-frozen static reference curve. It does not use held-out dynamic
velocity, correlation, displacement, MSD, or any fitted parameter.

The held-out responses are then, and only then,

\[
C_{{\rm dyn},r}(\ell)=\langle\mathbf v_{a,t}\!\cdot\!\mathbf
v_{a,t+\ell}\rangle_{a,t},
\]

and

\[
\widehat{\mathrm{MSD}}_r(H)=H\widehat C_{{\rm dyn},r}(0)
+2\sum_{\ell=1}^{H-1}(H-\ell)\widehat C_{{\rm dyn},r}(\ell),
\]

compared with the direct multiple-origin \(\mathrm{MSD}_r(H)\) from that
held-out run. The direct response and the correlation response are distinct
outputs even though the finite-horizon Green--Kubo identity relates them. The
existing validated reconstruction check must be applied independently to each
response packet; it is not evidence for the closure itself.

## Valid run-level holdout and blinding plan

At each occupancy, freeze dynamic IDs `101--106` as the development set and
`107--112` as the held-out test set before any dynamic response is read. Freeze
static-reference IDs `201--206` as the only source of
\(\overline C_{\rm fr}^{\rm dev}\). The source identifiers and seeds are
written into the preregistration before compilation.

Development runs may be used only for recorder/schema/invariance validation and
for verifying that the structural reducer returns a complete
\(Q_{{\rm tr},r}(0\ldots H-1)\) vector. They may not be used to tune the
definition, alter the predictor map, choose a lag window, or inspect a dynamic
correlation or MSD response. Holdout dynamic velocities must remain inaccessible
to the structural reducer and to protocol selection until the reviewer-signed
structural outputs, static reference curve, IDs, map, and scoring rule are
committed.

No T023 run is assigned to development or holdout. Six held-out run IDs per
occupancy are the outer uncertainty units; walkers, origins, and lags are
within-run observations only.

## Proposed scoring lock for reviewer decision

Before response unblinding, the reviewer must freeze a single run-level
comparison score for the full lag vector and a finite-horizon MSD comparison,
including weights, uncertainty calculation, and PASS/FAIL/INCONCLUSIVE
thresholds. The present Stage-A audit deliberately does not select those
outcome-scoring constants: they are a separate reviewer decision, not something
that may be optimised against T023 or future development/holdout responses. The
already frozen definition, raw-field contract, run IDs, and predictor map above
are sufficient to make that decision before data collection.

## Claim boundary and failure interpretation

A successful future T024 result could support only a held-out, finite-horizon
predictive closure at these two occupancies and fixed \(M\) and
\(\tau_{\rm bond}\). It would not by itself establish unique causality,
asymptotic \(D_\infty\), or robustness beyond the bounded packet.

Failure to predict held-out \(C_{\rm dyn}\) or finite-horizon MSD under the
frozen map would falsify this fixed-origin kernel-overlap closure, not the T023
association or every possible return-memory mechanism. It would require a
reviewer decision rather than an automatic flexible-kernel repair or parameter
scan.
