# T002 pilot independent-review packet

STATUS: STATIC REGULARIZATION CONTROL PASSES; OVERALL T002 REVIEW PENDING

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

## Static parity-aware regularization addendum

The raw cutoff is not used for the frozen bipartite control.  The independently
auditable follow-on comparison fixes T=256 and uses the eight run IDs as the
only outer replicates.  `audit_static_regularization.py` writes the per-run and
summary CSV tables.  Its predeclared estimators and acceptance threshold are:

| estimator | comparison baseline | paired/statistical result | decision |
|---|---|---:|---|
| two-step unweighted zero-frequency cutoff | diagnostic zero-asymptote | 0.001646 +/- 0.000634; z=2.59 | not accepted |
| one-step Fejer/Cesaro sum | direct MSD(256)/(4*256) | difference -4.53e-05 +/- 6.38e-05; z=0.710 | passes |
| two-step Fejer/Cesaro sum | direct MSD(256)/(4*256) | difference -4.53e-05 +/- 6.38e-05; z=0.710 | passes |

The Fejer kernel is [C(0)+2 sum_(s=1)^(T-1)(1-s/T)C(s)]/4.  It is the exact
finite-time stationary Green--Kubo identity for MSD(T)/(4T); therefore it is
the theoretically justified static convention.  It is explicitly a finite-time
transport reconstruction, not an asymptotic static diffusion coefficient.
The control passes under the predeclared |z| <= 2 rule.  No structural-memory
observable was added.
