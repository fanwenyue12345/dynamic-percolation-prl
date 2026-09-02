# T009 frozen calibration/holdout protocol

## Question

Can a single mode-resolved renewal tempering of the static velocity-correlation spectrum predict the independent `p=0.50, tau_bond=200` velocity correlation, full MSD, local exponent minimum, and long-time diffusion more accurately than a scalar exponential-filter null after calibrating exactly one amplitude at `p=0.50, tau_bond=100`?

## Frozen model

For the stationary frozen spectral representation
\[
C_{\rm frozen}(n)=\sum_j w_j\lambda_j^n,\qquad \omega_j=1-\lambda_j,
\]
T009 fixes
\[
\gamma_j(a,\tau)=\frac{a}{\tau}\omega_j^{-x},\qquad
x=\frac{d_{\rm piv}}{d_w}=\frac{3/4}{2.878}=0.260597637247,
\]
and the exact discrete-step survival factor \(s_j=\exp[-\gamma_j]\). The prediction is
\[
C_{\rm pred}(n)=\sum_jw_j(\lambda_js_j)^n.
\]
The only nonuniversal parameter is \(a\). No additive diffusion contribution is allowed.

The scalar null is frozen as
\[
C_{\rm null}(n)=C_{\rm frozen}(n)\exp[-an/\tau],
\]
using the same calibrated \(a\), so the comparison tests spectral selectivity rather than a second fitted scale.

## Split and calibration

Calibration is exclusively `p=0.50, tau_bond=100`. The amplitude is the nonnegative value minimizing the unweighted correlation SSE over integer lags 1 through 256; ties select the smaller amplitude. Calibration MSD, alpha, and diffusion are descriptive reconstruction checks only and do not alter \(a\).

The `p=0.50, tau_bond=200` holdout is never read by the fitting routine. Its velocity correlation, MSD, alpha minimum, and documented run-level long-time diffusion estimator are used only after the calibration output, formula, score, and null are frozen in this file.

## Required inputs and availability gate

The test requires a weighted frozen spectral table (`lambda,weight`), run-resolved dynamic correlation and MSD tables for both conditions, a run-resolved holdout diffusion table, and `PROVENANCE.json` with SHA-256 hashes for every input. Aggregate-only curves, PDF figures, T008 endpoint pairs, or datasets at another density do not satisfy this contract.

If any input is absent, aggregate-only, or lacks the required provenance, the outcome is **INELIGIBLE**. No amplitude is calibrated; no holdout comparison or scientific PASS/FAIL is assigned; no substitute observable, trajectory generation, parameter scan, or event-level intervention is allowed.

## Holdout decision

At the holdout, the mode-resolved prediction must strictly outperform the scalar null in correlation SSE, MSD SSE, absolute alpha-minimum value error, absolute alpha-minimum-location error, and absolute long-time-diffusion error. All five are required for **PASS**. Any other eligible outcome is **FAIL**, which closes this PRL theory route. A PASS permits only later independently authorized cross-density validation.
