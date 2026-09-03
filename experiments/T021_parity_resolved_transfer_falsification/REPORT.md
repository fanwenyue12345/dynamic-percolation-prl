# T021 report

Decision: **FAIL**. lambda_odd=2.43780623, lambda_even=2.45155793; held-out correlation R2=0.939699; DeltaS ratio=1.854434; direct-MSD R2=0.340712; endpoint ratio=1.393417. Frozen criteria require all three conditions. No alternatives were tested.

## Compact validation-figure contract

**Question:** does the preregistered two-parity damping transfer, calibrated only at tau=100, predict held-out tau=10 correlations and finite stationary MSD? **Data/provenance:** immutable T002 processed records at M=100, p=0.38: static, tau=100, and tau=10, eight independent run IDs each (24 curves, lags 0..256); `tables/input_validation.csv` records byte identity to `74fdd30e299937af266ab5b19bc3e93e24f33bc7`.

**Frozen formulas:** `C_pred(0;tau)=C_dyn,obs(0;tau)` and, for k>=1, `C_pred(k;tau)=exp[-lambda_parity(k)(100/tau)k/100] C_fr(k)`, with odd/even rates fitted only on their complete tau=100 parity subsets. The exact map is `MSD_pred(s)=s C_pred(0)+2 sum_(u=1)^(s-1)(s-u) C_pred(u)`.

**Axes and curves:** top is dimensionless velocity correlation C(k) versus lag k; bottom is stationary MSD(s) in lattice-step squared versus finite horizon s. Red lines are held-out observed correlation/stored direct MSD; dashed blue lines are frozen candidate correlation/Green--Kubo MSD. The figure prints held-out metrics and the criterion `R2_MSD >= 0.50`.

**Limit and conclusion:** all curves end at observed horizon 256, so no asymptotic Green--Kubo limit or D_infinity is estimated. Correlation shape transfers (`R2_C=0.939699`) but finite-MSD closure fails (`R2_MSD=0.340712<0.50`); it supports no predictive closure, Q_tr, or causal-mechanism claim. This report-only contract does not change frozen models, inputs, bootstrap, criteria, tables, or FAIL.
