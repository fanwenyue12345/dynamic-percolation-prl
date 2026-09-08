# T027 return-budget decomposition

Question: locate the T026 signed-return residual using existing data only.

The anchored response is `b_t`; the full-window response is `S_t`. The exact joint-bootstrap anchored balance is `Delta_b=T+U_background+R_contribution+epsilon_b`, with Delta_b=19.2775 [14.1253,24.7315] and epsilon_b=0.0000 [-0.0000,0.0000]. All 16 T026 masks are supported, so the separately reported support-convention difference `epsilon_sup=P_imm(all masks)-P_imm(supported masks)` is 0.0000 [0.0000,0.0000].

The full-window relation is `DeltaS-P_imm=(T-P_imm)+U_background+R_contribution+K+epsilon_b`. Thus the formerly ambiguous row is named `T-P_imm=0.8835 [-0.4677,2.1991]`, rather than a support term. Using only the frozen T026 pair increment, `P_pair-P_imm=0.4652 [0.4582,0.4716]`, the reconciled pair residual is `DeltaS-P_pair=16.8526 [11.6050,22.2076]`.

Figure contract: panel (a) shows the anchored `b` balance and its reconstruction residual; panel (b) shows the full-window immediate and pair residuals, their named contributions, and the zero support term. Bars are three-population-bootstrap means and whiskers are 95% intervals from the six development, six confirmation-dynamic, and six frozen-reference T026 records at p=0.45 and H=256. It is bookkeeping, not a causal attribution, predictive closure, or MSD test.
