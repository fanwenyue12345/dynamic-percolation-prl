# D001 Dynamic PBC Recorder Design

## Goal

Create an independently documented copy of the dynamic PBC simulator that preserves its stochastic dynamics and can optionally write compact, walker-resolved contiguous velocity records for T002.

## Design A

The copied C++ simulator retains the original initialization, seed construction, bond update, walker update, and legacy scientific-output paths. Recording is opt-in. At an eligible walker time step, the recorder saves each selected walker's integer change in `(wdx,wdy)` after the original `walkers_step` call relative to its value immediately before that call. The selected subset is deterministic IDs `0..record_walkers-1`; the recorder contains no random distribution or RNG reference.

`velocity.bin` stores signed 8-bit `(dx,dy)` pairs in C order `[recorded_steps, recorded_walkers, 2]`. A deterministic fixed-size buffered writer replaces any run-length-sized array and reports `recorded_steps * recorded_walkers * 2` bytes before recording. `record_stride` is accepted only as `1`, preserving the one-Monte-Carlo-step definition required for Green--Kubo use.

`--static` bypasses the entire bond-renewal call while leaving initialization and the walker step unchanged. Its seed is still the original deterministic hash of the literal CLI `--tau`, `M`, rounded `p`, seed base, and run index: the same static command reproduces a frozen realization, and changing `--tau` intentionally changes its seed even under `--static`.

## Safety and scope

Disabled recording creates no recording state and calls no RNG. Tests compare original/copy legacy output byte-for-byte, validate velocity values and reconstruction, file metadata, fixed-seed invariance, and zero renewal attempts in static mode. D001 excludes Green--Kubo interpretation and large bond-history logging.
