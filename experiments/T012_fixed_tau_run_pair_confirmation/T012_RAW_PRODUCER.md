# T012 simulator-side raw-artifact producer

`scripts/t012_raw_producer.py` is the only T012 producer. It implements the
renewing 2D PBC bond lattice and walker rule used by the raw contract. A run
starts with an initial tick-zero sample. Every positive integer tick performs:

1. independent bond renewal (`open→closed` probability `(1-p)/tau_bond`,
   `closed→open` probability `p/tau_bond`);
2. a walker step to a uniformly selected connected PBC neighbour, or no motion
   when isolated;
3. a structural and return sample after both operations.

The frozen physical configuration is `M=200`, `p=0.38`, `gamma=1`,
`tau_bond=50`, 64 walkers, IDs 201--224, and all integer ticks through an
explicit horizon (default 100000). The producer keeps edge signatures only in
memory while finalizing the batch; no staging artifacts form part of the raw
contract.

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
python3 scripts/run_t012_raw_producer.py --execute-physical --output /path/to/empty/output --horizon 100000
```

The final command was not invoked for this task. It must remain subject to
independent review and the production authorization gate.
