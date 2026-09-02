# T012 simulator-side raw-artifact producer

`cpp/t012_localmc_raw_recorder.cpp` is the physical T012 producer. It is a
separately instrumented extension translation unit that includes
`simulation/dynamic_pbc/main_localmc_pbc_t002.cpp`; its production loop calls
the canonical seed builder, local-MC update, and walker step. The Python file
`scripts/t012_raw_producer.py` is only the guarded build/manifest launcher.
A run starts with an initial tick-zero sample. Every positive integer tick
performs:

1. `K ~ Poisson(2*M^2/tau_bond)` sequential stored-edge selections, uniform
   with replacement, each using the canonical gamma=1 heat-bath update
   (`open→closed` with `1-p`, `closed→open` with `p`);
2. the canonical walker step to a uniformly selected connected PBC neighbour, or no motion
   when isolated;
3. a structural and return sample after both operations.

The frozen physical configuration is `M=200`, `p=0.38`, `gamma=1`,
`tau_bond=50`, 64 walkers, IDs 201--224, and all integer ticks through the
immutable `H=4096` horizon. `H=4096` is 81.92 renewal times and was selected
before any physical output, independently of association values. Its expected
batch renewal cost is 157,286,400 local-MC edge attempts; the directed-kernel
pass is part of the separately reviewed cost envelope. The producer keeps edge
signatures only in memory while finalizing the batch; no staging artifacts form
part of the raw contract.

For each run it writes exactly `run_metadata.json`, `structural_curves.json`,
and `return_curves.json`. The finalizer computes every directed ordered
component `K(left,right;t)` from post-walker centred edge signatures. An
identically zero curve is omitted, as specified by the sparse contract. It then
writes one immutable manifest with the 72 artifact hashes. The existing reader
and runner consume that manifest unchanged.

## Safe commands

Show the production configuration without reading or creating outcomes:

```bash
python3 scripts/run_t012_raw_producer.py --print-production-configuration
```

Create only a deterministic synthetic raw-shaped fixture for preflight:

```bash
python3 scripts/run_t012_raw_producer.py --write-synthetic-fixture /path/to/empty/output
```

The physical execution mode is deliberately explicit:

```bash
python3 scripts/run_t012_raw_producer.py --execute-physical --output /path/to/empty/output
```

The final command was not invoked for this task. It must remain subject to
independent review and the production authorization gate.
