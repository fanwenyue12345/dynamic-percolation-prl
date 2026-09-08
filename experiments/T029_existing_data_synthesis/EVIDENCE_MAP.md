# Compact evidence-to-target map

| Evidence | Conditions/protocol | Artifact | Supports | Does not support |
| --- | --- | --- | --- | --- |
| T001 static spectral theory | finite non-wrapping clusters; stationary starts; `p=.30,.38,.44` | `experiments/T001_static_cluster_spectral_validation/outputs/validation_report.md` | exact fixed-cluster MSD/correlation cancellation | renewal, escape, or dynamic prediction |
| Historical transport curve | `p=.380`, `M=200`, `gamma=1`; one initial origin; 20 pre-merged runs | `data/dynamic_pilot/` and `SOURCE_INVENTORY.md` | slow-renewal crossover; at `tau=10^5`, alpha minimum .1148122 at 1533 and recovery through .8 at 92137 | stationary MSD, run IDs, correlations, structure, escape |
| T023 | `p=.30,.45`, `M=100`, `tau=50`, `H=256`; 8 run IDs/occupancy, matched E/U | `T023.../PRODUCTION_RESULTS.json` | bounded local-kernel-change/return-memory association | general closure or unique causality |
| T024/T025-C/T026 | `p=.30,.45`, then `.45`; `M=100`, `tau=50`, `H=256` | T024/T025/T026 result records | controlled finite-window reconstruction; pair candidate INCONCLUSIVE | full signed-return/MSD closure or `D_infty` |
| T027 | existing T026 packet; E/U/R, 2,000 three-population bootstrap | `T027.../BALANCE_TABLE.json` | exact accounting; `U_background=16.6314 [11.7039,21.7615]` | causal origin, independent MSD prediction, slow-renewal result |
| T028 | `p=.45`, `M=100`, `tau=50`, `H=256`; 6 parents, 96 complete checkpoints | `T028.../CONTRIBUTION_TABLE.json` | exact conditional A/B/C bookkeeping | anchored-`b` conclusion (`-40.1589 [-320.1378,241.5858]` is **UNRESOLVED**), slow-crossover or `D_infty` claim |

## First prediction target (not executed)

Predict the **initial-time** MSD `M_dyn(t)=<|r(t)-r(0)|^2>` at `p=.380`,
`M=200`, `gamma=1`, and `tau_bond=10^5` for `10^3<=t<=10^5`; this contains
the stored alpha minimum and recovery. The static reference is a matched
operational quasi-static **initial-time** ensemble (`tau=100000001`), never a
substituted stationary multiple-origin curve.

Permitted primary inputs are the static reference, fixed model parameters, and
a preregistered structural/renewal observable obtained before revealing the
dynamic target MSD. No dynamic-MSD/alpha/tail/`D_infty` calibration is allowed.
On independently held-out runs, require RMS relative error <=10% over the
fixed log-time grid and 95% run-bootstrap upper bound <=15%. Existing tables
cannot be split because their contributors have no IDs; a future protocol must
reserve complete confirmation run IDs before target selection/rule calibration.

## One recommendation, not launched

At most one matched-protocol `p=.38`, `tau=10^5` recorder study should retain
independent run IDs, initial-time MSD, velocities/multiple origins, and
pre/post-renewal structural records over this interval, with a locked
development/confirmation split. It distinguishes the slow crossover from the
unrelated conditional `p=.45`, `H=256` diagnostics. Failing the fixed accuracy
criterion rules out this candidate bridge in this domain. Existing data cannot
answer it because it has no run IDs, velocities, bond states, or checkpoints.
