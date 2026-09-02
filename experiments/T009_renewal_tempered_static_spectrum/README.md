# T009 renewal-tempered static-spectrum theory/reanalysis

T009 is a bounded existing-data theory test. Its sole model is the frozen mode spectrum tempered by \(\gamma_j=a\tau^{-1}\omega_j^{-d_{\rm piv}/d_w}\), with one amplitude calibrated at `p=0.50, tau=100` and an independent `p=0.50, tau=200` holdout. The scalar exponential filter is a null, not an alternative fit. T007/T008 event-level interventions are explicitly outside this task.

Run the availability gate and reconstruction tests from the repository root:

```bash
python3 -m unittest discover -s experiments/T009_renewal_tempered_static_spectrum/tests -p 'test_*.py' -v
python3 experiments/T009_renewal_tempered_static_spectrum/analyze_t009.py
```

`PREREGISTRATION.md` is the authority for the split, model, score, and stop rule. `THEORY.md` gives the discrete-time derivation. If the availability gate is INELIGIBLE, this task records no calibration and no holdout PASS/FAIL.
