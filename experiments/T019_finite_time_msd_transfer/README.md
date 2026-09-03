# T019 — Preregistered finite-time MSD transfer

## Scientific question

Does the already frozen T018 `tau=10` candidate correlation curve, mapped by the exact finite discrete Green--Kubo identity, predict the independently stored stationary MSD curve over the observed horizons?

## Frozen calculation

No T018 formula, calibration split, or fitted rate may change.  At `tau=10`,

\[
C_{\rm pred}(0)=C_{\rm dyn,obs}(0),\qquad
C_{\rm pred}(k)=e^{-\lambda k/10}C_{\rm fr}(k),\quad \lambda=2.4446017457753584,
\]

and the only map is

\[
\mathrm{MSD}_{\rm pred}(s)=sC_{\rm pred}(0)+2\sum_{u=1}^{s-1}(s-u)C_{\rm pred}(u).
\]

The stored direct stationary-MSD curve is held-out target data only. `FROZEN_SPEC.json` locks all source identity, conventions, bootstrap, metrics, and decision criteria before derived outcomes are calculated.

## Scope

Only immutable T002 processed curves are used. Results end at `s=256`; they cannot establish an asymptotic transport coefficient, `D_infinity`, a causal mechanism, or a uniquely identified `Q_tr`.

## Reproduction

```bash
python3 experiments/T019_finite_time_msd_transfer/scripts/analyze_finite_time_msd_transfer.py
sh experiments/T019_finite_time_msd_transfer/scripts/render_validation_figure.sh
python3 -m unittest experiments/T019_finite_time_msd_transfer/tests/test_finite_time_msd_transfer.py -v
```
