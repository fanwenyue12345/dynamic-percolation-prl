# Dynamic PBC simulator instrumented for D001

`main_localmc_pbc_t002.cpp` is an opt-in, behavior-preserving instrumented
copy of the immutable original described in `SIMULATOR_AUDIT.md`.

## Build

```bash
g++ -std=c++17 -O2 -Wall -Wextra -pedantic main_localmc_pbc_t002.cpp -o dynamic_pbc_t002
```

## Recorder

The recorder is enabled only by `--trajectory-output PATH`. It writes a
time-major `(time, selected_walker, dx_dy)` int8 binary file and `PATH.json`.
Each pair is `(0,0)`, `(1,0)`, `(-1,0)`, `(0,1)`, or `(0,-1)`.
`--record-start` gives equilibration steps; the recording starts at its next
walker step. `--record-length` is the full window length. `--record-walkers`
accepts comma-separated zero-based IDs or `all`. Use `--record-stride 1` for
contiguous one-step Green--Kubo input; larger strides deliberately decimate
saved one-step velocities and reader correlation helpers reject them.

Before allocating, the simulator reports selected walkers, samples, expected
raw output bytes, and recorder-state bytes. The recorder consumes no random
numbers and observes only post-step unwrapped-displacement differences.

Metadata records requested run parameters, exact shape/dtype, source hash,
update order, static renewal-call count, and that walkers in one run share a
single evolving lattice rather than independent statistical runs.

## Reader and pilot

`scripts/trajectory_reader.py` loads and validates the metadata/binary pair,
reconstructs unwrapped coordinates, and supplies later-ready multiple-origin
MSD plus `C_x`, `C_y`, and dot-product velocity correlation helpers.

```bash
bash simulation/dynamic_pbc/scripts/run_t002_pilot.sh
```

The pilot produces only exact static, `tau=100`, `1000`, and `10000` at
`M=200`, `p=0.38`. Raw trajectories stay untracked in
`data/raw_dynamic_t002/`; a checksummed manifest and copied small metadata are
tracked under the D001 experiment.
