# T004 Fixed-Clock Density Control — Preregistration

T004 is the smallest discriminating follow-up to T003. It holds the bond
renewal clock fixed at `tau_bond=50` while changing occupancy probability from
the retained T003 reference `p=0.38` to the two new, independently generated
conditions `p=0.32` and `p=0.44`.

The full frozen protocol, including the single association criterion and
interpretation limits, is in `PREREGISTRATION.md`. No T004 raw record may be
generated before the preregistration commit is pushed.

After implementation, reproduce the complete control from repository root:

```bash
bash experiments/T004_fixed_tau_density_control/run_control.sh
```

Raw records will live under `data/raw/` and are intentionally ignored by Git.
The committed provenance manifest will record a SHA256 hash, byte count,
parameters, seed, and run ID for every new raw record.
