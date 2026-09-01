# Dynamic-percolation pilot data for T002

## Status and source policy

This is a **data-curation-only** pilot. It contains unmodified copies of small
pre-existing aggregate observables and does not perform T002 analysis.

**SOURCE DATA ARE IMMUTABLE.** The copied files originated from
`/Users/fanwenyue/Desktop/localmc_pbc_cpp no_analysis`, which was treated as
read-only. Source and copied-file SHA256 values are recorded in
[`MANIFEST.csv`](MANIFEST.csv).

## Selected conditions

All selected files have `M=200`, `p=0.380`, `gamma=1`, and sample times from
0 to 100000000. Each ensemble-MSD file reports `merged_from=20 runs`.

| Target directory | tau_bond / source `tau_update` | Role |
|---|---:|---|
| `static/` | 100000001 | Operational quasi-static control. It is not an independently labelled static trajectory dataset; its update interval exceeds the recorded maximum time by one step. |
| `tau_1e3/` | 1000 | Requested renewal condition. |
| `tau_1e4/` | 10000 | Requested renewal condition. |
| `tau_1e5/` | 100000 | Requested renewal condition. |
| `tau_1e6/` | 1000000 | Requested renewal condition. |
| `fast_renewal/` | 100 | Fastest selected available condition; a candidate comparison point for an annealed-limit check. |

Each directory contains the original-name aggregate ensemble-MSD table and its
pre-existing derived-alpha companion. The 12 data files occupy **844419 bytes**
(about 0.84 MB total); no individual file exceeds 90 MB.

## File format

The ensemble-MSD data are UTF-8 whitespace-delimited tables:

```text
# t  msd_avg  msd_sem  n_runs
```

`t` is the simulation sampling time, `msd_avg` is the pre-merged ensemble
mean-squared displacement from the single origin at `t=0`, `msd_sem` is the
reported across-run standard error, and `n_runs` is 20. The alpha files are
also whitespace-delimited:

```text
# 1: t_eff   2: alpha_eff
```

They are derived from the corresponding aggregate MSD file (`msd_avg`), rather
than from particle-resolved samples.

## Independent-run and coordinate information

The available MSD headers identify a merge of 20 runs but provide neither the
individual run IDs nor their seeds. They also do not record walker IDs or the
number of walkers. The inspected scheduler configuration defaults to 2000
walkers while the inspected C++ source defaults to 1000; this discrepancy means
the actual walker count for these pre-existing files is **unknown**.

The inspected C++ source stores one bond network and an ensemble of walkers
within a run, so its model design has walkers sharing that run's lattice history.
The selected merged tables do not themselves encode this association or pin the
precise source-code revision.

No wrapped or unwrapped coordinates appear in the curated data. The inspected
C++ implementation accumulates unwrapped displacements internally to form its
MSD, but no `x_unwrapped`, `y_unwrapped`, wrapped coordinates, trajectories,
or trajectory reconstruction information are saved here.

## T002 suitability and missing records

The pilot can support file-format checks and reproduction of the existing MSD
and alpha curves. It is **not ready** for the proposed T002 walker-step
Green–Kubo calculation or structural-memory analysis because it lacks:

- `run_id`, `walker_id`, `x_unwrapped`, and `y_unwrapped`;
- pre/post-renewal bond configurations or compact update histories;
- selected bond IDs, actual flip flags, and walker positions before renewal;
- a separately labelled static trajectory control.

See [`SOURCE_INVENTORY.md`](SOURCE_INVENTORY.md) for the source inspection and
the distinction between documented facts and unavailable information.

## Reproduce the curation and verify identity

Run from the repository root. These commands copy files without changing the
source, then compare the source/copy hashes shown in the manifest:

```bash
source_base='/Users/fanwenyue/Desktop/localmc_pbc_cpp no_analysis/pbc_valley_analysis/emsd_all_localmc_pbc200'
shasum -a 256 "$source_base"/EMSD_localmc_pbc_M200_p0.380_modetau*_gamma1*.txt
shasum -a 256 data/dynamic_pilot/{static,tau_1e3,tau_1e4,tau_1e5,tau_1e6,fast_renewal}/*.txt
```

For a full byte-identity check using the manifest, run:

```bash
awk -F, 'NR > 1 {gsub(/"/, "", $1); gsub(/"/, "", $2); print $4 "  " $1; print $4 "  data/dynamic_pilot/" $2}' data/dynamic_pilot/MANIFEST.csv | shasum -a 256 -c
```

The command prints two `OK` lines per manifest row when the immutable source
and curated copy match their recorded checksums.
