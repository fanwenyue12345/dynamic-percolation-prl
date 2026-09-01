# T002 pilot independent-review packet

STATUS: INCONCLUSIVE

Outer replicates are exactly the eight independent run IDs per condition. Walkers are averaged only within a run because they share its lattice/RNG history.

Source-ID gate passed for all 24 trajectories; every metadata source ID matches b119684905ff497460881cca964a90167dbcfa82. Exact static controls have bond_update_attempts=0.

The direct stationary MSD and discrete Green--Kubo reconstruction are compared at lag 256. D_GK=[C(0)+2 sum(C(s),s=1..256)]/4 and D_MSD=(d/dt MSD_direct)/4 from least-squares lags 128..256.

| condition | direct-vs-GK z at lag 256 | paired D difference z |
|---|---:|---:|
| static | 0.0291 | 10.3 |
| dynamic_tau100 | 0.0417 | 0.418 |
| fast_tau10 | 0.0669 | 0.623 |

One-step return correlations: static C(1)=-0.384058 +/- 0.0177; dynamic tau=100 C(1)=-0.391518 +/- 0.00362.

The static even-lag correlation remains C(256)=0.160382 +/- 0.0149; its undamped parity structure makes an unregularized finite-cutoff static D_GK unsuitable for comparison with the zero long-lag MSD slope.

Interpretation is limited to this T002 transport check; no structural-memory observable was measured or inferred.
