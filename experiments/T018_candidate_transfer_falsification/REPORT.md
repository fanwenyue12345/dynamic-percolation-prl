# T018 — Candidate transfer falsification report

## Question and preregistered candidate

This packet tests one normalized frozen-kernel damping form, frozen before derived outcomes in `FROZEN_SPEC.json`:

\[
C_{\mathrm{pred}}(0;\tau)=C_{\mathrm{dyn,obs}}(0;\tau),\qquad
C_{\mathrm{pred}}(k;\tau)=e^{-\lambda(100/\tau)k/100}C_{\mathrm{fr}}(k)\quad(k\ge1).
\]

Only `lambda` is fitted, exclusively from condition means at `tau=100` across every positive lag 1--256. `tau=10` is held out. The observed `C_dyn(0)` is an explicit boundary condition, not a full transport prediction.

## Data and method

The only inputs are the 24 immutable T002 processed run-resolved curves: `static`, `dynamic_tau100`, and `fast_tau10`, eight independent run IDs each, at `M=100`, `p=0.38`, and lags 0--256. `input_validation.csv` confirms exact schema, lag coverage, and byte identity to source commit `74fdd30e299937af266ab5b19bc3e93e24f33bc7`. Primary uncertainty resamples run IDs independently within each condition (10000 fixed-seed replicates).

`S(T)=C(0)+2 sum_{k=1}^T C(k)` is reported only through finite observed `T=256`.

## Results

Calibration gives `lambda=2.44460175` (bootstrap 95% interval [1.97343270, 2.93637248]). On held-out `tau=10`, full-curve `R2=0.939562` (95% [0.916654, 0.953358]) and `RMSE=0.00706333` (95% [0.00619927, 0.00831261]).

The finite observed `Delta S(256)` is `0.11799996` (95% [0.08256599, 0.15532374]); the candidate gives `0.22328919` (95% [0.18799826, 0.26110027]). Their signs agree and their magnitude ratio is `1.892282` (95% [1.507129, 2.536296]).

## Preregistered decision: PASS

PASS required all of: `R2 >= 0.50`; matching `Delta S(256)` sign; and magnitude ratio in `[0.5, 2.0]`. The fixed candidate therefore records **PASS**. No alternative formula, parameter, parity correction, amplitude factor, or post-hoc lag window was considered.

## Figure contract

**Question:** does the calibrated single-rate damping transfer reproduce held-out `tau=10` return correlations and finite `S(T)`?  **Data:** T002 processed curves, eight run IDs per condition; curve tables and source checks are above.  **Axes:** top panel is correlation `C(k)` versus lag `k`; bottom is the exact finite cumulative `S(T)` versus horizon `T`.  **Curves:** red is observed held-out dynamic data, blue dashed is the one-rate candidate; the `k=0` point is the declared observed boundary.  **Physical interpretation:** the panel is only a falsification test for this scalar damping form.  **Validity:** all lines end at observed horizon 256; uncertainty is quantified by the run-ID bootstrap metric intervals and per-lag run SEM in the table.  **Conclusion:** it establishes only the candidate's PASS/FAIL status; it does not establish `Q_tr`, a mechanism, an asymptotic Green--Kubo limit, or `D_infinity`.

## Limitations

The input record is processed-curve level; absent raw velocity archives remain a strengthening reproducibility limitation. This packet runs no simulation and does not modify T010, T011, or `manuscript/`.
