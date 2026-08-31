# Spectral (t_\xi) Evidence Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Integrate the independently computed spectral-gap figure into the manuscript so that the physical interpretation of the fitted valley time (t_\xi) is explicit and testable.

**Architecture:** Copy the figure into the manuscript-local `figures/` directory. Place one concise verification paragraph and figure at the end of the frozen-cluster confined-exploration subsection, where it connects the spectral representation to the fitted time. Extend the appendix derivation with the model-specific transition operator and the cluster-weighted spectral timescale.

**Tech Stack:** RevTeX 4.2, pdfLaTeX/latexmk, existing PDF figure asset.

---

### Task 1: Add the local figure asset

**Files:**
- Create: `figures/spectral_txi_evidence.pdf`

- [ ] **Step 1: Copy the supplied read-only figure into the local manuscript asset directory.**

Run:

```bash
cp "/Users/fanwenyue/Desktop/localmc_pbc_cpp no_analysis/submission_msd_alpha_figures/figures/spectral_txi_evidence.pdf" figures/spectral_txi_evidence.pdf
```

- [ ] **Step 2: Confirm that the manuscript-local PDF exists and reports one readable page.**

Run:

```bash
pdfinfo figures/spectral_txi_evidence.pdf | rg '^Pages:'
```

Expected: `Pages: 1`.

### Task 2: Establish the spectral meaning of the fit time

**Files:**
- Modify: `apssamp.tex:777-825`

- [ ] **Step 1: Add the frozen-walk transition operator and spectral-gap definition.**

Insert the model-specific relations

```tex
P=I-\tfrac14(D-A),\qquad \lambda_1=\mu_1/4,\qquad t_\xi^{\mathrm{spec}}=1/\lambda_1=4/\mu_1.
```

and state that the factor four follows from choosing each lattice direction with probability (1/4).

- [ ] **Step 2: Add the independent validation paragraph and figure.**

Define the saturated-MSD weight (w_C=n_C\xi_C^2), distinguish the frozen-lattice KWW fit from the spectral computation, report the two observed slopes and their (R^2) values, and state the finite-(p<p_c) qualification.

- [ ] **Step 3: Include the figure with a self-contained caption.**

The caption must define: (M=200); 20 frozen configurations; the combinatorial Laplacian (L=D-A); the weight (n_C\xi_C^2); panel A's unit-slope guide and (0.94) result; panel B's (1.51) result and the (d_w/2=1.435) reference.

### Task 3: Add derivational support in the appendix

**Files:**
- Modify: `apssamp.tex:956-1006`

- [ ] **Step 1: State the cluster spectral time and its saturated-MSD average.**

Add

```tex
\tau_C^{\mathrm{spec}}=4/\mu_1(C),\qquad
\tau_{\mathrm{spec}}=\frac{\sum_C n_C\xi_C^2\tau_C^{\mathrm{spec}}}{\sum_C n_C\xi_C^2}.
```

- [ ] **Step 2: State what the comparison proves and what it does not.**

The appendix must preserve the distinction between a rigorous spectral relaxation time and the effective KWW time, whose approximately constant proportionality is an empirical independent check.

### Task 4: Compile and inspect the final artifact

**Files:**
- Verify: `apssamp.pdf`

- [ ] **Step 1: Run the full LaTeX build.**

Run:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex
```

Expected: exit code `0` and an updated `apssamp.pdf`.

- [ ] **Step 2: Check references and graphics.**

Run:

```bash
rg -n -F 'undefined references' apssamp.log
rg -n -F 'LaTeX Error' apssamp.log
```

Expected: no matching lines.

- [ ] **Step 3: Render the page containing the new figure and inspect it for clipping, legibility, and caption completeness.**

Run:

```bash
pdftoppm -f 6 -l 7 -png -r 144 apssamp.pdf /private/tmp/apssamp-spectral-check/page
```

Expected: the figure, labels, and caption fit cleanly in the RevTeX layout.
