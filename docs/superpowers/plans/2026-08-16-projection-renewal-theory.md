# Projection-Renewal Theory Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the projection-and-renewal theoretical main line and supporting detailed derivations to the target manuscript.

**Architecture:** Keep only the conceptual bridge and testable effective closure in the main text. Move microscopic master-equation algebra, frozen-cluster spectra, cluster-scale mixture, and renewal-window algebra to three appendices.

**Tech Stack:** RevTeX 4.2, LaTeX, existing model notation.

---

### Task 1: Add the main-text theory framework

**Files:**
- Modify: `apssamp.tex:711` before Results

- [ ] **Step 1: Insert the `Theory framework` section with the projected-dynamics subsection.**

State the joint master equation for `Pi_t(i,b)`, the generalized projected position equation, `tau_ren(C,x)`, and `Lambda(C,x)`. Mark the latter renewal-time relation as an effective closure.

- [ ] **Step 2: Insert the frozen-cluster support subsection.**

State the spectral-sum result, the ensemble-level origin of KWW, `alpha ~= d_f/d_w`, and the combined effective MSD formula.

### Task 2: Add detailed appendices

**Files:**
- Modify: `apssamp.tex:809` before acknowledgments

- [ ] **Step 1: Add Appendix A with the bond-correlation and projection derivation.**

- [ ] **Step 2: Add Appendix B with finite-cluster spectra and the cluster-scale KWW argument.**

- [ ] **Step 3: Add Appendix C with renewal windows and the long-time diffusion-tail relation.**

### Task 3: Verify the manuscript

**Files:**
- Create: `apssamp.pdf`

- [ ] **Step 1: Compile.** Run `latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex` and require exit code 0.
- [ ] **Step 2: Check labels.** Run `rg -n 'Reference `sec:theory|Reference `app:' apssamp.log`; require no results.
- [ ] **Step 3: Render.** Use `pdftoppm` to render all pages containing the theory and appendices, then inspect for clipped or overflowing equations.
