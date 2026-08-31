# Escape-mechanism integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Integrate the walker-centred sensitivity--escape--diffusion mechanism into the APS manuscript without presenting proposed escape measurements as completed results.

**Architecture:** Keep operational definitions in the Model, derive the testable transport clock in the Theory framework, and revise the Results placeholders, Discussion, and Conclusion to distinguish established MSD/spectral evidence from future cluster-resolved tests. Use $d_J$ for the Jaccard distance, reserve $Q_{\rm topo}$ and $Q_{\rm Lag}$ for fixed-anchor and Lagrangian correlations, and define $\tau_{\rm ren}$ from the latter.

**Tech Stack:** LaTeX (REV\TeX{} 4.2), `latexmk`, Poppler (`pdftoppm`, `pdfinfo`).

---

### Task 1: Normalize walker-centred structural observables

**Files:**
- Modify: `apssamp.tex:597-785`
- Test: `apssamp.tex` label/reference scan after compilation

- [ ] **Step 1: Replace the ambiguous Jaccard notation only in the cluster-renewal section.**

Use `$d_{J,t}$` in the definition and replace `$I_\chi$` and `$\mathcal S_\chi$` by `$I_J$` and `$\mathcal S_J$`.  Retain `$\chi$` elsewhere if it denotes a different quantity.

- [ ] **Step 2: Make gain and loss measurable both as counts and normalized fractions.**

Define `$G_t^+=|C_t^+\setminus C_t^-|$`, `$G_t^-=|C_t^-\setminus C_t^+|$`, followed by `$g_t^\pm=G_t^\pm/s_t^-$`; retain `$G_t^{\rm acc}=|\Delta s_t|$` as an auxiliary size-gap statistic.

- [ ] **Step 3: Separate fixed-anchor from Lagrangian cluster persistence.**

Define a fixed-anchor overlap `$J_{\rm topo}(\Delta t)$` using `$C(\mathbf X_t,\mathbf b_{t+\Delta t}^+)$`, and define `$J_{\rm Lag}(\Delta t)$` using the walker position at both times.  Normalize each by its large-lag baseline to obtain `$Q_{\rm topo}$` and `$Q_{\rm Lag}$`, and define `$\tau_{\rm ren}$` from the integrated `$Q_{\rm Lag}$`.

- [ ] **Step 4: Compile and scan references.**

Run: `latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex`

Expected: exit status 0 and no undefined labels/references after the final LaTeX pass.

### Task 2: Define escape-resolved observables and the transport clock

**Files:**
- Modify: `apssamp.tex:after Eq. (empirical_renewal_time)`
- Modify: `apssamp.tex:939-980`
- Test: equation labels resolve in compiled manuscript

- [ ] **Step 1: Add event-level escape definitions in the Model.**

Define `$T_{\rm esc}(t)=\inf\{\Delta t>0:X_{t+\Delta t}\notin C_t^-\}$`, a windowed indicator `$I_{\rm esc}(t)$`, and specify that a finite observation window must be reported when measuring it.

- [ ] **Step 2: Add predictive statistics rather than claimed measurements.**

Define `$\eta_{\rm esc}(d_J,g_+,s)=P(I_{\rm esc}=1\mid d_J,g_+,s)$`, `$\mathcal S_{\rm esc}(s)=P_{\rm chg}(s)P_{\rm esc|chg}(s)$`, and `$\mathcal S^+_{\rm esc}(s)=\langle g_+I_{\rm esc}\mid s\rangle$`.  State that these are future discriminating observables.

- [ ] **Step 3: Extend the theory from a structural renewal clock to an escape clock.**

After the `$\tau_{\rm chg}$` comparison, define `$\lambda_{\rm esc}=\lambda_{\rm chg}\eta_{\rm esc}$` only as a dilute-event approximation, then define `$\tau_{\rm esc}$` primarily from the measured waiting-time distribution of successful escapes.  Add the renewal-reward diagnostic `$D_{\rm esc}\simeq\langle\ell_{\rm esc}^2\rangle/(4\langle\tau_{\rm esc}\rangle)$` and state that `$D_{\rm esc}\approx D_\infty$` is a test, not a result.

- [ ] **Step 4: Compile and scan references.**

Run: `latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex`

Expected: exit status 0 and no undefined labels/references after the final LaTeX pass.

### Task 3: Align Results placeholders and interpretive sections

**Files:**
- Modify: `apssamp.tex:1244-1387`
- Test: visual review of resulting Results/Discussion pages

- [ ] **Step 1: Update the cluster-sensitivity Results placeholder.**

Request future panels for `$P(G_+)$`, `$P(G_-)$`, `$P(d_J)$`, `$P_{\rm chg}(s)$`, `$I_J(s)$`, `$\mathcal S_J(s)$`, and low-dimensional escape-efficiency curves.  State that broad distributions or scaling must be measured before any exponent/collapse claim.

- [ ] **Step 2: Update the renewal-time Results placeholder.**

Request separate `$Q_{\rm topo}$` and `$Q_{\rm Lag}$`, `$\tau_{\rm ren}/\tau_{\rm bond}$`, the `$\Lambda$` crossover, the successful-escape waiting-time distribution, and the diagnostic comparison `$D_{\rm esc}$` versus `$D_\infty$`.

- [ ] **Step 3: Rewrite Discussion and Conclusion around evidence versus prediction.**

Keep static geometry, spectral filling time, and the MSD crossover as established evidence.  Present the sensitivity-to-escape chain as the next decisive test, state the fixed-anchor/Lagrangian distinction and critical wrapping-cluster caveat, and end by identifying the accessible topology lifetime and escape statistics as the transport-relevant clocks.

- [ ] **Step 4: Build, render, and visually inspect the changed pages.**

Run: `latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex && pdftoppm -f 7 -l 12 -png -r 160 apssamp.pdf /private/tmp/apssamp-escape-review/page`

Expected: exit status 0; Results, Discussion, figure captions, and appendices have no clipped/overlapping text.

### Task 4: Final manuscript verification

**Files:**
- Modify: no further content changes unless verification finds a defect
- Test: `apssamp.pdf`

- [ ] **Step 1: Run a clean final compilation and diagnostics scan.**

Run: `latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex && ! rg -n 'LaTeX Warning: Reference .* undefined|Undefined control sequence|^!' apssamp.log`

Expected: exit status 0.

- [ ] **Step 2: Confirm output metadata.**

Run: `pdfinfo apssamp.pdf | rg 'Pages|Page size|File size'`

Expected: one readable letter-size PDF with nonzero file size.
