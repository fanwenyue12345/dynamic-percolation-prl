# D001 instrumentation validation

## Scientific question and hypothesis

This task tested whether the read-only dynamic PBC local-MC simulator can be copied and instrumented to create compact contiguous walker velocities without changing its stochastic dynamics. The hypothesis was that reading the unwrapped displacement before and after the existing walker update can provide this data without any recorder RNG calls.

## Source understanding

Yes. `simulation/dynamic_pbc/SIMULATOR_AUDIT.md` records the source provenance and checksum, initialization, RNG seed construction, PBC coordinates, shared lattice history, and actual step ordering. The audited legacy source is preserved as the immutable, byte-identical repository baseline `simulation/dynamic_pbc/reference/main_localmc_pbc_original.cpp`; it must not be edited, and the automated regression verifies its SHA256 before compilation. The general selected-bond update is state dependent: open-to-closed has probability `gamma*(1-p)` and closed-to-open has probability `gamma*p` after uniform edge selection. For the production value `gamma=1`, however, `P(b_new=1 | b_old=1)=p` and `P(b_new=1 | b_old=0)=p`, so each selected bond update is distributionally a fresh `Bernoulli(p)` redraw independent of its previous state.

## Instrumentation and validation result

The instrumented source is `simulation/dynamic_pbc/main_localmc_pbc_t002.cpp`. Its opt-in recorder stores signed int8 `(dx,dy)` in `[steps, selected_walkers, 2]` order, using a fixed 64 KiB output buffer plus two selected-walker int32 pre-step vectors. The recorder has no RNG reference or distributions.

`simulation/dynamic_pbc/tests/run_tests.sh` passed six tests on 2026-09-01:

1. the repository-local immutable reference source has the audited SHA256;
2. reference versus instrumented disabled-recording legacy output is byte-identical;
3. enabled recording leaves the same legacy output byte-identical;
4. int8 value domain, binary shape/size, metadata, and cumulative reader reconstruction are valid;
5. run IDs and recorded deterministic seeds differ as required; and
6. `--static` has zero renewal attempts and reproduces the reference `tau=0` no-renewal walker output.

Thus the instrumented code can generate compact walker-resolved contiguous velocity input suitable for subsequent Green--Kubo calculations, but no Green--Kubo quantity is calculated here.

## Static control and independence

`--static` bypasses bond renewal exactly and retains initialization plus the original walker rule. Its seed policy deliberately retains the literal `--tau` inside the legacy hash. The exact-static and `tau=100` pilot executions with the same run ID therefore use the same legacy seed value: these are paired/common-random-number controls across the two conditions, not an accidental duplication. Independent run IDs are the top-level independent samples within each condition for T002 uncertainty estimates. Walkers in a single run share a network and RNG history and must not be treated as independent runs.

## Small M=200 pilot

The technical pilot used M=200, p=0.38, gamma=1, 64 total walkers, 16 recorded walkers, 64 contiguous record steps, and max_time=100. It contains two top-level independent run IDs for static, tau=100, tau=1000, and tau=10000; static and tau=100 are paired by their matching run IDs and legacy seed values. Each raw `velocity.bin` is exactly 2048 bytes (`64 * 16 * 2`); fixed writer plus pre-step working memory is 65664 bytes. Eight raw files are ignored under `data/raw_dynamic_t002/`; their relative paths, parameters, seeds, sizes, and SHA256 values are committed in `outputs/manifests/pilot_velocity_manifest.csv`.

## Reproduction

```bash
simulation/dynamic_pbc/tests/run_tests.sh
python3 simulation/dynamic_pbc/scripts/read_velocity.py DATA_DIR
```

Pilot parameters and conditions are in `simulation/dynamic_pbc/configs/pilot_m200_p038.json`. Build commands and source/copy regression commands are in `simulation/dynamic_pbc/BUILD.md`.

## Limitations and open questions

The recorder requires `--record-stride 1` so each datum remains a physical one-step velocity. The pilot is a technical pipeline check, not a production statistical sweep. Raw trajectories are intentionally local/ignored. No Green--Kubo interpretation, large structural bond-history logging, or tau >= 1e5 pilot was performed. Future bond history, if needed, should use an initial edge bitset plus compact `(time, edge_id, old_state, new_state)` events and sparse checkpoints.

GIT BRANCH: `agent/physics-research-codex/1556af8c73e4`

GIT COMMIT: current branch HEAD after reviewed minor corrections.

GITHUB PUSH STATUS: Reviewed-corrections commits pushed to `origin/agent/physics-research-codex/1556af8c73e4`.

D001 INSTRUMENTATION PASSED WITH LIMITATIONS
