# D001 instrumentation validation

## Scope

D001 instruments the original dynamic PBC simulator to create compact,
contiguous walker-resolved velocity input for later T002 Green--Kubo work. It
does not calculate correlations, diffusion constants, or scientific transport
conclusions.

## Required validation answers

| Question | Answer and evidence |
| --- | --- |
| Is the original precisely understood and documented? | Yes. `simulation/dynamic_pbc/SIMULATOR_AUDIT.md` records the verified SHA256, state construction, seed construction, update ordering, degree-normalized walker rule, wrapping/unwrapping, shared-network dependence, and exact static path. |
| Does disabled recording reproduce original dynamics? | Yes. The automated `test_disabled_recording_is_identical_to_original_scientific_output` compiles both sources and obtains byte-identical small-run EMSD outputs for identical inputs and seed. |
| Can compact contiguous Green--Kubo-ready velocities be generated? | Yes. The opt-in writer stores time-major signed int8 `(dx,dy)` values; `record_stride=1` retains contiguous one-step data. The reader validates the binary/metadata pair, reconstructs unwrapped coordinates, and exposes later-ready `C_x`, `C_y`, dot-product correlation, and multiple-origin MSD helpers. |
| Is independent-run/shared-lattice structure recorded? | Yes. Metadata includes run ID and seed and explicitly says walkers in a run share a single evolving bond lattice; run-ID/seed separation is an automated test. |
| Is exact static control available and verified? | Yes. `tau_bond <= 0` skips the renewal call entirely. Metadata reports `bond_update_calls=0`; equal explicit seeds for `tau=0` and `tau=-7` produce identical recorded velocity files. |
| Is the small M=200, p=0.38 pilot ready? | Yes. The ignored raw directory holds one `4096 x 4 x 2` trajectory (32768 bytes) for exact static and each of `tau_bond=100`, `1000`, and `10000`. Committed manifest and copied metadata provide paths, hashes, parameters, and file sizes. |

## Numerical and test evidence

The fresh automated suite has six passing tests: reader reconstruction;
instrumented-versus-original no-recorder regression; allowed velocity set;
writer/reader round trip; metadata/array-size consistency; run identities and
seeds; and exact static no-renewal behavior. Each pilot uses `gamma=1`; under
that condition a selected bond is independently redrawn from `Bernoulli(p)`.

## Limitation

For general `gamma != 1`, the original source uses a local Markov renewal, not
an unconditional Bernoulli redraw. This is documented explicitly and does not
affect the requested `gamma=1` pilot. The four recorded walkers share one
lattice realization, so they provide conditional within-lattice statistics;
independent lattice histories require distinct run IDs.

## Reproduction

```bash
cd simulation/dynamic_pbc
python3 -m unittest tests/test_trajectory_reader.py tests/test_simulator_instrumentation.py -v
cd ../..
bash simulation/dynamic_pbc/scripts/run_t002_pilot.sh
```

GIT BRANCH: `agent/physics-research-codex/e748ce4d518c`

GIT COMMIT (validated implementation checkpoint): `64e2188`

GITHUB PUSH STATUS: pushed through the validated implementation checkpoint; final D001 documentation is committed and pushed with this task handoff.

D001 INSTRUMENTATION PASSED WITH LIMITATIONS
