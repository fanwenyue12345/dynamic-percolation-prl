# T012 physical recorder, raw artifact, and reader contract

This is a pre-production interface specification. It does not authorize a
simulation, allocate run IDs, or contain physical outcomes. The only committed
raw inputs are synthetic raw-shaped test fixtures created in temporary test
directories.

## Immutable manifest

The producer writes one UTF-8 JSON manifest with schema
`t012-physical-manifest-v1`. It is immutable (`immutable: true`) and lists IDs
201 through 224 once, in that order. Each run declares exactly three unique,
SHA-256-pinned paths beneath the manifest directory:

1. `run<id>/run_metadata.json` (`metadata`)
2. `run<id>/structural_curves.json` (`structural`)
3. `run<id>/return_curves.json` (`returns`)

There are exactly 72 raw-artifact hashes. The manifest pins the unmodified
sealed-estimator SHA-256 `3be67d18272728e1b1d0163a8706faea7b90a989fa4e6ade3959031921cee18a`.
The reader rejects added/missing IDs, reordered IDs, noncanonical roles, paths
outside the manifest directory, altered bytes, and a different estimator hash.

## Recorder output

`run_metadata.json` uses schema `t012-raw-artifact-v1` and records the run ID;
the single common, strictly increasing integer `time_grid` beginning at zero;
fixed parameters `M=200`, `p=0.38`, `tau_bond=50`, `gamma=1`; the walker rule
`uniform_connected_neighbor_or_stay_if_isolated`; and the integer run seed.
It also records simulator and recorder source SHA-256 values and recorder
protocol text.

`structural_curves.json` stores `same_run[t]` and the sparse directed ordered
kernel map `donor_pair_components[other_run_id][t] = K(run_id, other_run_id;t)`.
An absent key is exactly the zero curve. `return_curves.json` stores
`return_even[t]` and `return_odd[t]`. All arrays match `time_grid` exactly and
are finite.

The recorder uses the same post-renewal walker state convention as the dynamic
PBC simulation: at tick `t`, renew bonds, perform the walker update, then
sample the correlations. No interpolation or rebinning is permitted. All 24
runs must have identical grids.

## Persistent crossings and censoring

The metadata declares `threshold: "exp(-1)"`, structural persistence span 16,
and return persistence span 8. `T_S`, `T_E`, and `T_O` each use either
`{"status":"observed","time": integer_tick}` or
`{"status":"right_censored","time":null}`. `T_S` is calculated from
`Q(t)=[same_run(t)-baseline(t)]/[same_run(0)-baseline(0)]`; `T_E` and `T_O`
use the two return curves. An observed value is the first tick beginning a
complete at-or-below-threshold persistence block. A right-censored declaration
requires that no such full block exists on the recorded grid.

The reader recomputes all three values from the curves and rejects a mismatched
declaration. A valid censoring declaration reaches the sealed estimator as an
undefined crossing and produces `NOT_ELIGIBLE_FOR_PRODUCTION`; it is never
silently dropped or resampled.

## Deterministic reader and runner

`scripts/t012_physical_adapter.py` is the only raw reader. It validates all
hashes and fields before constructing `RunPacket(run_id, same_run,
donor_pair_components, return_even, return_odd)`. It starts no simulation and
does not discover files.

`scripts/t012_raw_producer.py` is the simulator-side writer. It samples tick
zero once, then samples each integer grid point only after independent bond
renewal and the walker step. It creates all 24 in-memory run records before
writing the final three-file-per-run raw tree, so the directed ordered kernels
can be finalized without an extra raw staging format.

`scripts/run_physical_t012.py --manifest <manifest> --output <empty-dir>`
imports the unchanged sealed estimator. For a valid uncensored input it writes
the immutable manifest copy, estimator table, 10,000 fixed-seed bootstrap
draws, 20,000 fixed-seed full permutations, seeds, raw/source hashes, and the
`t012-decision-v1` decision. Before manifest access, the CLI verifies that the
runtime bytes of `t012_inference.py` match its sealed SHA-256 pin. For physical
inputs, both `decision` and `physical_result` are exactly `PASS` or
`FAIL_INCONCLUSIVE` under the frozen gates. Synthetic fixtures are explicitly
labelled `SYNTHETIC_FIXTURE_ONLY`, never a physical result. Malformed, missing, and
hash-mismatched inputs terminate before estimator evaluation; censored inputs
write a fail-closed decision with `statistical_gates_pass: false` and the
observed failure.
