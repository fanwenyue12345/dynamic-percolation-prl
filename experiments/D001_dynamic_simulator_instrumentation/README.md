# D001: dynamic simulator instrumentation

## Scientific question

Can the original dynamic-percolation simulator produce compact, contiguous,
walker-resolved one-step velocities for a later Green--Kubo analysis without
changing its stochastic dynamics?

## Hypothesis and scope

An opt-in recorder that observes post-step unwrapped displacements can capture
`(dx,dy)` in signed 8-bit integers without consuming RNG values or changing
the original update order.  D001 validates instrumentation only; it does not
estimate correlations, diffusion constants, or Green--Kubo integrals.

## Outputs

The simulator, reader, tests, configurations, raw-file manifests, and final
validation report are under this task directory and `simulation/dynamic_pbc/`.
Raw binary trajectories are generated in `data/raw_dynamic_t002/`, which is
intentionally ignored by Git.

## Reproduction

From the repository root:

```bash
cd simulation/dynamic_pbc
python3 -m unittest tests/test_trajectory_reader.py tests/test_simulator_instrumentation.py -v
cd ../..
bash simulation/dynamic_pbc/scripts/run_t002_pilot.sh
```
