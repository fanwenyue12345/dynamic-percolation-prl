# T009 renewal-tempered static-spectrum — preflight report

## Scientific question

T009 asks whether a single mode-resolved renewal tempering of the frozen velocity-correlation spectrum can outperform a scalar exponential-filter null at the independent `p=0.50, tau_bond=200` holdout after calibrating its only nonuniversal amplitude at `p=0.50, tau_bond=100`.

## Frozen derivation and reconstruction

For a frozen reversible walker operator, the velocity spectral measure gives
\[
C_{\rm frozen}(n)=\sum_jw_j\lambda_j^n.
\]
The frozen mode-resolved law is
\[
\gamma_j=a\tau^{-1}(1-\lambda_j)^{-d_{\rm piv}/d_w},\qquad
C_{\rm pred}(n)=\sum_jw_j\left[\lambda_j e^{-\gamma_j}\right]^n,
\]
with \(d_{\rm piv}/d_w=(3/4)/2.878=0.260597637247\). The conversion \(e^{-\gamma_j}\) is the exact one-step survival factor in discrete simulation time. The corresponding product notation \(C_{\rm pred}=C_{\rm frozen}\Phi\) defines \(\Phi\) as the ratio of the two spectral sums where the frozen correlation is nonzero; it is not an independently inferred filter.

For either the primary or scalar-null correlation, the reconstruction is exactly
\[
M(n)=nC(0)+2\sum_{k=1}^{n-1}(n-k)C(k),\quad
K(n)=C(0)+2\sum_{k=1}^{n}C(k),\quad
\alpha(n)=\frac{nK(n)}{M(n)},
\]
and \(D_F(n)=M(n)/(4n)\). For stable finite modes, \(D_\infty=\frac14\sum_jw_j(1+q_j)/(1-q_j)\), \(q_j=\lambda_je^{-\gamma_j}\). No additive diffusion term is permitted. The null is \(C_{\rm null}(n)=C_{\rm frozen}(n)e^{-an/\tau}\), using the same single calibration amplitude \(a\).

## Frozen calibration/holdout decision

The amplitude would be fitted only to the `p=0.50, tau=100` velocity correlation over lags 1--256. The holdout `p=0.50, tau=200` would then compare the two models in correlation SSE, MSD SSE, alpha-minimum value error, alpha-minimum location error, and long-time diffusion error. All five must favor the mode-resolved model for PASS; otherwise an eligible comparison is FAIL. The complete fixed definition is in `PREREGISTRATION.md` and `config.json`.

## Provenance and availability result

The input gate is **INELIGIBLE**. The seven required frozen inputs are absent:

1. a `p=0.50` frozen spectral table;
2. run-resolved `p=0.50, tau=100` velocity correlation and MSD;
3. run-resolved `p=0.50, tau=200` velocity correlation, MSD, and diffusion;
4. input SHA-256 provenance.

The inspected repository alternatives are not substitutes. T002's run-resolved tables are explicitly `p=0.38` (`config.json` SHA-256 `e7653c40b54a2e5d621de8b63718072ba5b32b6cddc296e8c83f3ba7da023e36`; `stationary_curves.csv` SHA-256 `5f2e69584cb892dfcdb5559500677c127357c6c97ee27adced6bbd27044df83a`). T008's `p=0.50` file is 96 selected-event, `H=64` paired endpoint records (`paired_records.json` SHA-256 `29075b86206284f74b584ecfac9b244f809057e8acf1d2a66010de5bbf8bb0b7`), not stationary spectra or full dynamic curves. The historical aggregate pilot manifest is `p=0.38`, contains no run-resolved velocity correlation, and has SHA-256 `00c6a68fde74eb855729de4838fbda3ae074dedacb3dc6db075e342f01ad082a`.

## Holdout classification and interpretation

No calibration amplitude was fitted, no holdout curve was read by the comparison routine, and no dynamic MSD was used to infer \(\Phi\). The holdout classification is therefore **INELIGIBLE (not evaluated)**, not PASS or scientific FAIL. It does not test the renewal-tempered hypothesis and cannot support, refute, or rescue any transport mechanism claim. Under the frozen gate, the only scientifically valid next state is to retain this result as data-infeasible unless provenance-complete pre-existing inputs are supplied; no new simulation, replacement observable, parameter scan, or T007/T008 intervention is authorized by T009.
