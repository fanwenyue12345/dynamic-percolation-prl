# T022 — Fixed-clock local-kernel-persistence transport-release control

Frozen before trajectories: `M=100`, `gamma=1`, `tau_bond=50`, only `p={0.30,0.45}`; frozen and renewing conditions, eight independent runs each, 64 walkers, 100 fixed probes, burn-in 512, record 1024, horizon 256. Structural predictor is fixed-probe `t_struct(p)`; targets are matched-baseline direct release `Delta M_p` and correlation release `W_p=H Delta C_p(0)+2 sum_(k=1)^(H-1)(H-k)Delta C_p(k)`. No transfer fit is allowed.

Primary bootstrap independently resamples run IDs in all four conditions and recomputes the all-distinct-run probe null. PASS requires per-condition reconstruction `|z|<=2`, plus joint-bootstrap anti-ordering fraction at least 0.80 for both `(t_struct(.30)-t_struct(.45))*(DeltaM_.30-DeltaM_.45)<0` and the corresponding `W` product. At most 0.20 falsifies; otherwise inconclusive. Raw probe masks, velocities, metadata, and hashes must be retained.
