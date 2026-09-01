# T002 pilot independent-review packet

STATUS: REVIEW PENDING

Outer replicates are exactly the eight independent run IDs per condition. Walkers are averaged only within a run because they share its lattice/RNG history.

The archived source-ID gate covers all 24 trajectories; every metadata source ID matches b119684905ff497460881cca964a90167dbcfa82. The frozen-network control has bond_update_attempts=0.

The sole common finite-time comparison is the per-run Fejer reconstruction D_F(256)=[C(0)+2 sum_(s=1)^255 (1-s/256) C(s)]/4 paired with the matching direct endpoint MSD_direct(256)/(4*256). `tables/finite_time_comparison_per_run.csv` reports all 24 pairs; `tables/diffusion_summary.csv` reports their condition-level means, outer-run SEMs, and paired z values.

| condition | paired D_F(256)-endpoint z |
|---|---:|
| static | 0.71 |
| dynamic_tau100 | 0.35 |
| fast_tau10 | 0.592 |

One-step return correlations: static C(1)=-0.384058 +/- 0.0177; dynamic tau=100 C(1)=-0.391518 +/- 0.00362.

The static even-lag correlation remains C(256)=0.160382 +/- 0.0149. The raw cutoff D_GK=[C(0)+2 sum_(s=1)^256 C(s)]/4 and the direct 128--256 MSD slope are retained only as diagnostics in the two tables; neither is a common finite-time transport comparison.

The static parity audit in `tables/static_gk_regularization_summary.csv` selects the Fejer finite-time identity: its paired frozen-network endpoint z is 0.710, while the two-step unweighted zero-frequency cutoff remains a diagnostic and is not accepted.

D_F(256) is a finite-time MSD-derived transport coefficient (finite-time Green--Kubo reconstruction), not D_\infty or an asymptotic diffusion coefficient. In particular, this pilot does not establish a nonzero static diffusion constant. An asymptotic dynamic D_\infty claim would require a stable longer-time window with independent-run uncertainty. Interpretation is limited to this T002 transport check; no structural-memory observable was measured or inferred.
