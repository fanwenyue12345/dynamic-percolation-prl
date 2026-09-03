# T010 read-only reproducibility entry point

`MANIFEST_READONLY.json` seals the original preregistration, frozen estimator
implementation, reported analysis outputs, and the raw-file hashes contained
in the original production provenance. It changes no T010 convention, result,
or interpretation.

First verify the entire immutable input/output packet without writes:

```bash
python3 scripts/reproduce_readonly.py .
```

For an independent numerical recomputation, provide a **new, absent** scratch
directory. The command checks the original manifest first, symlinks only raw
inputs into the scratch tree, copies the frozen aggregation code there, and
writes recomputed analysis only under that scratch directory:

```bash
python3 scripts/reproduce_readonly.py . --recompute \
  --scratch-dir /absolute/new/location/t010_recompute
```

The recomputation implements the specified episode closure audit: episode
indexing and censoring, restricted KM mean, walker-local lag-32 Bartlett
regularization, run-ID bootstrap, direct finite-horizon estimator, and the
closure `4 D_episode = Sigma / restricted_mean_escape_time_H`. It leaves the
original `production/` tree untouched.
