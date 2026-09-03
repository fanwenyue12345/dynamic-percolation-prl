# T020 — Parity-resolved residual attribution

## Exact diagnostic

For every observed horizon, `R_total=MSD_direct-MSD_pred` is exactly split into `R_recon=MSD_direct-MSD_GK[C_obs]` plus `R_odd` and `R_even_nonzero`, the Green--Kubo weighted observed-minus-candidate correlation differences at odd and nonzero-even lags. The frozen T018 candidate is unchanged; no fit or alternative is considered.

## Endpoint result

At `s=256`, total residual is `-29.104603`; reconstruction residual `-0.146264`; odd contribution `-114.768970`; nonzero-even contribution `85.810631`. Their identity closes to numerical precision. Primary 95% bootstrap intervals are in `parity_residual_curve.csv`.

## Figure contract

Question: which exact finite-lag terms generate the held-out MSD residual? Data: immutable T002 static and fast-tau10 run-resolved curves, 8 run IDs each; all 24 inputs are byte-audited. Axes: horizon `s` versus MSD residual contribution. Curves: total, direct-versus-observed reconstruction, odd, and nonzero-even observed-minus-candidate Green--Kubo parts. Interpretation: this attributes the failed closure to parity-cancelling correlation residuals, not to a new model. Validity: finite horizons through 256 only; no Q_tr, mechanism, asymptote, or D_infinity follows.
