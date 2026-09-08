# T027 existing-data return-budget decomposition

## Question and data

Using only T026's six development, six confirmation-dynamic, and six frozen-reference records at `p=0.45`, locate the accounting gap between the immediate changed-mask predictor and the full signed return budget. No raw data are changed and no new event term is fitted.

## Definitions

For each eligible origin, the original proxy is `b_t=2 sum_(l=1)^(H-1) (H-l) v_t dot v_(t+l)`. The full-window signed return contribution is `S_t=|sum_(j=0)^(H-1)v_(t+j)|^2-sum_(j=0)^(H-1)|v_(t+j)|^2`. They coincide only after additional averaging assumptions; T027 retains `K=Delta(S-b)` explicitly.

Eligible dynamic origins are partitioned exactly once into changed supported events `E`, attempted-but-locally-unchanged supported events `U`, and `R` (everything else). The reported balance is `Delta b=T+U_background+R_contribution`; the full-budget discrepancy is `Delta S-P_imm=(T-P_imm)+U_background+R_contribution+K`, with the already recorded pair increment reported separately.

## Main result

`U_background=16.6314 [11.7039,21.7615]` is the largest omitted accounting term. `T=2.6461 [1.5067,3.6388]`; `K=-0.1971 [-1.2671,0.8656]`; and the pair increment is `0.4652 [0.4582,0.4716]`. This diagnoses a locally unchanged renewing-network background, not a frozen counterfactual or causal mechanism.

## Figure contract

`results/return_budget_balance.png` and `.pdf` use the locked T026 archive and 2,000 three-population bootstrap draws. The x-axis names full budget, immediate prediction, transfer, unchanged background, remainder, and response-definition gap; the y-axis is signed return-budget contribution. Bars are means and whiskers are 95% bootstrap intervals. The plot demonstrates accounting scale only; it does not demonstrate a predictive closure or a mechanism.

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
