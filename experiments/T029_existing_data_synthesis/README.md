# T029 — Existing-data evidence synthesis and first prediction target

## Scientific question and method

This task reconciles reviewed non-manuscript T026--T028 records and traces the
historical `p=0.38` transport curve without new simulations, fits, or manuscript
edits. It reads immutable pre-merged aggregate MSD/derived-alpha tables only.

## Main result

The manuscript anchor is `data/dynamic_pilot/`: `p=0.380`, `M=200`,
`gamma=1`, one origin at `t=0`, 20 pre-merged runs. At `tau_bond=10^5`, stored
`alpha_eff` has minimum `0.1148122` at `t=1533` and first reaches 0.8 at
`t=92137`. T027 is accepted as `H=256` accounting-only; T028 is technically
reproducible but its anchored-`b(H)` primary comparison remains **UNRESOLVED**.
Neither is evidence about this slow-renewal crossover.

## Outputs and figure contract

`results/p038_existing_data_overview.png` and `.pdf` show the stored
single-origin MSD `M(t)=<|r(t)-r(0)|^2>` (log-log) and stored derived
`alpha_eff(t)` (log-time), for `tau_bond=10^2...10^6` plus the operational
quasi-static `tau_bond=100000001` control. Colours identify renewal time; the
red `10^5` curve is the selected target. No plotted quantity is re-estimated.

The curves support a historical initial-time crossover, not stationary MSD,
velocity correlations, bond structure, escape, run-level uncertainty, or an
independent prediction. Source hashes are in `results/source_sha256.txt`.

## Reproduction

```bash
python3 -m venv experiments/T029_existing_data_synthesis/.venv
experiments/T029_existing_data_synthesis/.venv/bin/python -m pip install -r experiments/T029_existing_data_synthesis/requirements.txt
experiments/T029_existing_data_synthesis/.venv/bin/python -m unittest experiments/T029_existing_data_synthesis/tests/test_existing_data_overview.py -v
experiments/T029_existing_data_synthesis/.venv/bin/python experiments/T029_existing_data_synthesis/build_existing_data_overview.py
```

`EVIDENCE_MAP.md` gives provenance, the protocol-explicit prediction target,
and the one non-executing recommendation.
