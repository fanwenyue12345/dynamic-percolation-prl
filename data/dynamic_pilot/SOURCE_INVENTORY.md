# Source inventory: dynamic-percolation pilot

**Inventory time:** 2026-09-01 (Asia/Shanghai)  
**Source directory (read only):** `/Users/fanwenyue/Desktop/localmc_pbc_cpp no_analysis`  
**Source-data policy:** SOURCE DATA ARE IMMUTABLE. No source files were changed, renamed, or removed during this inventory.

## Scope and result

The source contains pre-merged ensemble-MSD tables and derived local-exponent
(`alpha_eff`) tables under `pbc_valley_analysis/emsd_all_localmc_pbc200/`.
For `M=200, p=0.380`, the requested dynamic time-scale values are available:
`tau_bond = 10^3, 10^4, 10^5, 10^6`. A fast case (`10^2`) and an
operationally quasi-static control (`100000001`, one step longer than the
reported maximum time) are also present.

No walker-resolved trajectory files, raw `x/y` coordinate files, per-run
trajectory files, bond-update/event logs, selected-bond IDs, flip flags, or
pre/post-renewal bond configurations were found in the source data directories.
`outputs/` is empty. The available MSD tables have already been merged across
20 runs, and do not expose run IDs or walker IDs.

The accompanying `main_localmc_pbc.cpp` is an implementation/configuration
source, not copied data. It keeps wrapped site positions and unwrapped
displacements in memory and writes scalar ensemble MSD; it does not establish
that raw trajectories for these particular merged tables remain available.

## Source artifacts selected for the compact pilot

| Source path | File name | Size (bytes) | Format and available fields | p | M | tau_bond | Runs | Walkers | Time range | Coordinate type | Purpose / notes |
|---|---|---:|---|---:|---:|---:|---:|---|---|---|---|
| `pbc_valley_analysis/emsd_all_localmc_pbc200/` | `EMSD_localmc_pbc_M200_p0.380_modetau100_tau100_gamma1.txt` | 95071 | UTF-8 whitespace table: `t, msd_avg, msd_sem, n_runs` | 0.380 | 200 | 100 | 20 | Not recorded | 0–100000000 | No coordinates; scalar MSD only | Fast-renewal candidate |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau1000_tau1000_gamma1.txt` | 95073 | `t, msd_avg, msd_sem, n_runs` | 0.380 | 200 | 1000 | 20 | Not recorded | 0–100000000 | No coordinates; scalar MSD only | Requested dynamic case |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau10000_tau10000_gamma1.txt` | 95075 | `t, msd_avg, msd_sem, n_runs` | 0.380 | 200 | 10000 | 20 | Not recorded | 0–100000000 | No coordinates; scalar MSD only | Requested dynamic case |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau100000_tau100000_gamma1.txt` | 95077 | `t, msd_avg, msd_sem, n_runs` | 0.380 | 200 | 100000 | 20 | Not recorded | 0–100000000 | No coordinates; scalar MSD only | Requested dynamic case |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau1000000_tau1000000_gamma1.txt` | 95079 | `t, msd_avg, msd_sem, n_runs` | 0.380 | 200 | 1000000 | 20 | Not recorded | 0–100000000 | No coordinates; scalar MSD only | Requested dynamic case |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau100000001_tau100000001_gamma1.txt` | 95083 | `t, msd_avg, msd_sem, n_runs` | 0.380 | 200 | 100000001 | 20 | Not recorded | 0–100000000 | No coordinates; scalar MSD only | Quasi-static operational control, not a separately labelled static file |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau100_tau100_gamma1_alpha_avg.txt` | 45645 | UTF-8 whitespace table: `t_eff, alpha_eff` | 0.380 | 200 | 100 | Not stated separately | Not recorded | Derived from EMSD up to 100000000 | No coordinates | Existing alpha companion for fast case |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau1000_tau1000_gamma1_alpha_avg.txt` | 45647 | `t_eff, alpha_eff` | 0.380 | 200 | 1000 | Not stated separately | Not recorded | Derived from EMSD up to 100000000 | No coordinates | Existing alpha companion |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau10000_tau10000_gamma1_alpha_avg.txt` | 45649 | `t_eff, alpha_eff` | 0.380 | 200 | 10000 | Not stated separately | Not recorded | Derived from EMSD up to 100000000 | No coordinates | Existing alpha companion |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau100000_tau100000_gamma1_alpha_avg.txt` | 45651 | `t_eff, alpha_eff` | 0.380 | 200 | 100000 | Not stated separately | Not recorded | Derived from EMSD up to 100000000 | No coordinates | Existing alpha companion |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau1000000_tau1000000_gamma1_alpha_avg.txt` | 45653 | `t_eff, alpha_eff` | 0.380 | 200 | 1000000 | Not stated separately | Not recorded | Derived from EMSD up to 100000000 | No coordinates | Existing alpha companion |
| same | `EMSD_localmc_pbc_M200_p0.380_modetau100000001_tau100000001_gamma1_alpha_avg.txt` | 45716 | `t_eff, alpha_eff` | 0.380 | 200 | 100000001 | Not stated separately | Not recorded | Derived from EMSD up to 100000000 | No coordinates | Existing alpha companion for quasi-static control |

## Simulation configuration and reproducibility metadata

| Source path | File name | Size (bytes) | Format / fields | Purpose / notes |
|---|---|---:|---|---|
| source root | `main_localmc_pbc.cpp` | 38302 | C++ source; CLI settings include `m`, `p`, `tau`, `gamma`, run index, seed base, maximum time, number of walkers, and sample schedule | Documents the intended dynamic local-MC model and that unwrapped displacements are accumulated in memory. Exact code version used for these source files is not recorded. |
| source root | `localmc_pbc.sub` | 3060 | SLURM shell configuration; parameters include `m`, `p`, `mode`, `tau`, `gamma`, `max_time`, `n_particles`, and run index | Scheduler default says 2000 walkers, while the inspected C++ source default is 1000. The selected data headers do not record which was used, so walker count is deliberately left unknown. |

## Missing trajectory/structural information

The following T002-relevant information is absent from the curated source
tables and was not reconstructed:

| Needed field or record | Availability |
|---|---|
| `run_id` | Absent; only `merged_from=20 runs` is reported |
| `walker_id` | Absent |
| `time` | Available only as aggregate sampling time `t` |
| `x_unwrapped`, `y_unwrapped` | Absent |
| wrapped `x`, `y` | Absent |
| pre- or post-renewal bonds / compact bond history | Absent |
| selected bond IDs / actual flip flags | Absent |
| walker position immediately before renewal | Absent |
| individual dynamic trajectories | Absent |
| independently produced static trajectory control | Absent; the available `tau=100000001` table is used only as a quasi-static operational control |

Consequently, these files are suitable for plotting/checking pre-existing
ensemble MSD and alpha curves, but are **not sufficient** to reconstruct the
walker-step Green–Kubo correlation or structural-memory observables requested
for T002.
