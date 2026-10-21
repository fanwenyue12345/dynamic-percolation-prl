# T018 — Preregistered candidate-transfer falsification

## Scientific question

Can one normalized, single-rate exponential damping of the frozen velocity-correlation kernel, calibrated only at dynamic `tau_bond=100`, predict the held-out dynamic `tau_bond=10` correlation shape and finite-horizon Green--Kubo sum?

## Hypothesis

For positive lag, the candidate transfer is

\[
C_{\rm pred}(k;\tau)=\exp[-\lambda(100/\tau)k/100]C_{\rm fr}(k),\qquad k=1,\ldots,256.
\]

The single nonnegative `lambda` is calibrated at `tau=100` over all lags 1--256.  At lag zero only, observed dynamic `C_dyn(0)` is inserted as a declared boundary condition; it is not a transport prediction.

`FROZEN_SPEC.json` was written before reading derived curve outcomes.  It locks the source identity, formula, calibration split, bootstrap, metrics, and PASS/FAIL decision.  `tau=10` is never used to calibrate the transfer.

## Scope and limitations

Inputs are only the immutable, processed T002 run-resolved curves. No simulation or archive retrieval is permitted. This is one falsification attempt, not a search for a successful transfer. The finite horizon is `T=256`; the packet cannot establish a causal mechanism, `Q_tr`, an asymptotic Green--Kubo limit, or `D_infinity`.

## Reproduction

```bash
python3 experiments/T018_candidate_transfer_falsification/scripts/analyze_candidate_transfer.py
python3 -m unittest experiments/T018_candidate_transfer_falsification/tests/test_candidate_transfer.py -v
```
