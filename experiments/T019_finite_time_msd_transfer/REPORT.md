# T019 — Finite-time MSD transfer report

## Frozen question and map

This is the one authorized extension of the frozen T018 candidate. It fixes `lambda=2.44460175`, the `tau=100` calibration / `tau=10` held-out split, and the observed `C_dyn(0)` boundary convention. For `tau=10`, `C_pred(0)=C_dyn,obs(0)` and `C_pred(k)=exp(-lambda*k/10) C_fr(k)` for `k>=1`; no direct-MSD datum fits a parameter.

The only correlation-to-MSD map is the exact finite discrete stationary Green--Kubo identity

\[
MSD_{pred}(s)=sC_{pred}(0)+2\sum_{u=1}^{s-1}(s-u)C_{pred}(u),\qquad s=0,\ldots,256.
\]

The target is the independently stored `fast_tau10` direct stationary MSD at every horizon. All 24 T002 processed input files are byte-matched to `74fdd30e299937af266ab5b19bc3e93e24f33bc7`; `input_validation.csv` records schema and lags 0--256.

## Result: preregistered FAIL

For the held-out mean curve, `R2=0.289224` (primary independent condition-level run-ID bootstrap 95% interval [-0.228984, 0.654685]) and `RMSE=17.141647` (95% [12.079776, 22.263034]). At `s=256`, stored direct MSD is `71.158992` (95% [68.488435, 74.099714]) and prediction is `100.263595` (95% [91.795519, 108.728320]). The endpoint residual (direct minus predicted) is `-29.104603`; predicted/direct endpoint ratio is `1.409008` (95% [1.281025, 1.543584]).

The fixed rule requires `R2>=0.50`, positive observed/predicted endpoints, and endpoint ratio in `[0.5,2.0]`; it records **FAIL**. Bootstrap intervals quantify uncertainty but do not amend the frozen point-estimate decision.

## Figure contract

**Question:** whether the frozen correlation candidate transfers to the stored direct finite-time MSD. **Data:** eight independent run IDs each for immutable static and held-out dynamic `tau=10` T002 processed curves (`M=100`, `p=0.38`); all 24 inputs are audited. **Top axis:** direct or predicted stationary `MSD(s)` against finite horizon `s`. **Lower axis:** direct minus prediction residual over the same horizons. **Curves:** red is stored direct target; blue dashed is the fixed T018 correlation map; gray is the residual, not a fit. **Meaning:** agreement is a bounded prediction from a frozen return kernel to a finite direct-MSD curve. **Validity:** only observed horizons through 256 and an eight-run condition-level bootstrap are present. **Conclusion:** this records the predeclared candidate result; it neither identifies `Q_tr` nor supports a causal mechanism, asymptotic Green--Kubo limit, or `D_infinity`.

## Limitations

The direct-MSD record shares the original T002 experiment with the processed correlation record but is not used in calibration; it is a held-out observable rather than an independently generated trajectory ensemble. The raw velocity archive remains unavailable, a strengthening reproducibility limitation. No simulation, archive retrieval, T010/T011 change, or manuscript change occurred.
