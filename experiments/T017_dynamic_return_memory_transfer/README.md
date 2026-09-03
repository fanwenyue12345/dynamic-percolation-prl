# T017 — Dynamic Return-Memory Transfer

## Scientific question

At the three immutable T002 conditions, how do the observed finite-lag, run-resolved velocity-step correlation curves and their discrete Green--Kubo partial sums differ between the frozen network and two renewing networks?

## Scope and fixed analysis

The packet uses only the 24 processed T002 per-run curves fixed in `FROZEN_INPUTS.json`: eight run IDs for static, dynamic `tau_bond=100`, and dynamic `tau_bond=10`, all at `M=100`, `p=0.38`, and `gamma=1`. It reports lags `0..256`, with no tail fitting, extrapolation, `Q_tr`, mechanism, prediction, or `D_infinity` claim.

The analysis convention was frozen before calculation. It uses

`S(T) = C(0) + 2 sum_{k=1}^T C(k)`

and labels `128..256` only as a predeclared observed late-lag reporting window. It is not a long-time limit.

Run ID is the only outer uncertainty unit. The primary 95% intervals are 10,000 independently resampled condition-level bootstrap replicates. The matched static/dynamic-`tau_bond=100` bootstrap is an explicitly secondary paired sensitivity.

## Reproduction

```bash
python3 experiments/T017_dynamic_return_memory_transfer/scripts/analyze_return_memory.py
python3 -m unittest discover -s experiments/T017_dynamic_return_memory_transfer/tests -v
```

## Outputs

- `tables/run_resolved_correlations.csv`: each source curve plus its exact contribution to the finite sum.
- `tables/condition_summary.csv`: primary independent-bootstrap condition summaries of `C(k)` and `S(T)`.
- `tables/delta_summary.csv`: primary independently resampled dynamic-minus-static summaries.
- `tables/parity_summary.csv`: `C(0)`, odd, and nonzero-even contributions to `S(256)` and the predeclared observed 128--256 interval.
- `tables/paired_tau100_sensitivity.csv`: clearly labelled secondary matched-run sensitivity.
- `REPORT.md`: definitions, provenance, results, finite-horizon limits, and figure contracts.

The source processed curves contain the T002 provenance but the archived raw velocity records are not retrieved or used here; this remains a strengthening reproducibility limitation.
