# T027 existing-data return-budget decomposition

## Question and data

Using only T026's six development, six confirmation-dynamic, and six frozen-reference records at `p=0.45`, locate the accounting gap between the immediate changed-mask predictor and the full signed return budget. No raw data are changed and no new event term is fitted.

## Definitions

For each eligible origin, the original proxy is `b_t=2 sum_(l=1)^(H-1) (H-l) v_t dot v_(t+l)`. The full-window signed return contribution is `S_t=|sum_(j=0)^(H-1)v_(t+j)|^2-sum_(j=0)^(H-1)|v_(t+j)|^2`. They coincide only after additional averaging assumptions; T027 retains `K=Delta(S-b)` explicitly.

Eligible dynamic origins are partitioned exactly once into changed supported events `E`, attempted-but-locally-unchanged supported events `U`, and `R` (everything else). The explicit anchored-response identity is `Delta b=T+U_background+R_contribution+epsilon_b`, where `epsilon_b` is the numerical reconstruction residual. The full-budget discrepancy is `Delta S-P_imm=(T-P_imm)+U_background+R_contribution+K+epsilon_b`. All 16 masks are supported, so `epsilon_sup=P_imm(all masks)-P_imm(supported masks)=0` is reported separately from `T-P_imm`. With the locked T026 pair increment, `Delta S-P_pair=Delta S-P_imm-(P_pair-P_imm)`.

## Main result

`U_background=16.6314 [11.7039,21.7615]` is the largest omitted accounting term. `Delta b=19.2775 [14.1253,24.7315]` reconstructs with `epsilon_b=0.0000 [-0.0000,0.0000]`; `T-P_imm=0.8835 [-0.4677,2.1991]`, `epsilon_sup=0`, and `K=-0.1971 [-1.2671,0.8656]`. The locked pair increment is `0.4652 [0.4582,0.4716]`, leaving `Delta S-P_pair=16.8526 [11.6050,22.2076]`. This diagnoses a locally unchanged renewing-network background, not a frozen counterfactual or causal mechanism.

## Figure contract

`results/return_budget_balance.png` and `.pdf` use the locked T026 archive and 2,000 three-population bootstrap draws. Panel (a) shows `Delta b`, its E/U/R components, and `epsilon_b`; panel (b) shows `Delta S-P_imm`, `T-P_imm`, E/U/R and response-definition terms, the zero support term, the locked pair increment, and `Delta S-P_pair`. The y-axis is signed return-budget contribution; bars are means and whiskers are 95% bootstrap intervals. The plot demonstrates accounting scale only; it does not demonstrate a predictive closure or a mechanism.

## Reproduction

Use the existing T026 data and a task-local virtual environment. The direct
analysis and figure dependencies are pinned in `requirements.txt`; no T026
input, definition, seed, or bootstrap setting is changed.

```bash
python3 -m venv experiments/T027_return_budget_decomposition/.venv
experiments/T027_return_budget_decomposition/.venv/bin/python -m pip install -r experiments/T027_return_budget_decomposition/requirements.txt
experiments/T027_return_budget_decomposition/.venv/bin/python -m unittest discover -s experiments/T027_return_budget_decomposition/tests -v
experiments/T027_return_budget_decomposition/.venv/bin/python experiments/T027_return_budget_decomposition/analyze_t027.py
```

The generated `BALANCE_TABLE.csv`, `BALANCE_TABLE.json`, `REPORT.md`, and
`return_budget_balance.{png,pdf}` replace only the T027 derived artifacts.

## Limit

The complete supported-mask convention yields `R=0`; that is a support convention, not evidence that no remaining physics exists. Any future frozen-like local-transition counterfactual requires a human decision.
