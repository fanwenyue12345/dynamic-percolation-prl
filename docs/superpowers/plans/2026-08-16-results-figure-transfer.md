# Results Figure Transfer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Integrate the four selected source figures into `apssamp.tex` without editing the source project's `main.tex`.

**Architecture:** Copy the required PDF assets into a target-local `figures/` directory, then reference only those copies from the target manuscript. Insert the model schematic after the walker rule and build Results as static geometry, dynamic MSD/alpha, then effective fit parameters.

**Tech Stack:** RevTeX 4.2, LaTeX, PDF graphics, Poppler/PyPDF rendering tools.

---

### Task 1: Localize the source graphics

**Files:**
- Create: `figures/schematic.pdf`
- Create: `figures/percolation_walks.pdf`
- Create: `figures/perc_prob_vs_p.pdf`
- Create: `figures/msd_M200_p0p380_fitting.pdf`
- Create: `figures/msd_M200_p0p500_fitting.pdf`
- Create: `figures/alpha_M200_p0p380_fitting.pdf`
- Create: `figures/alpha_M200_p0p500_fitting.pdf`
- Create: `figures/fit_params_Dinf_vs_p_M200_pmax0p500.pdf`
- Create: `figures/comparison_params_vs_p_Dinf_tau1000.pdf`

- [ ] **Step 1: Create the target figure directory.**

Run: `mkdir -p figures`

- [ ] **Step 2: Copy the nine source PDF assets without modifying the source project.**

Run: `cp Diffusion_in_Dynamic_Confinement(2)/{schematic.pdf,percolation_walks.pdf,perc_prob_vs_p.pdf,msd_M200_p0p380_fitting.pdf,msd_M200_p0p500_fitting.pdf,alpha_M200_p0p380_fitting.pdf,alpha_M200_p0p500_fitting.pdf,fit_params_Dinf_vs_p_M200_pmax0p500.pdf,comparison_params_vs_p_Dinf_tau1000.pdf} figures/`

- [ ] **Step 3: Verify every copied asset is present and readable.**

Run: `find figures -maxdepth 1 -name '*.pdf' -print | sort`

Expected: nine PDF paths, including both model panels, the static reference, five dynamic-fit panels, and the parameter comparison.

### Task 2: Add the model schematic to the target manuscript

**Files:**
- Modify: `apssamp.tex:405-413`

- [ ] **Step 1: Insert one two-panel `figure*` after the walker rule.**

The figure must include `figures/schematic.pdf` and `figures/percolation_walks.pdf`, describe the open-neighbour hopping rule and representative trajectory, and use `\label{fig:model_schematic}`.

- [ ] **Step 2: Verify the label is unique.**

Run: `rg -n '\\label\{fig:model_schematic\}' apssamp.tex`

Expected: exactly one match.

### Task 3: Populate the first two Results subsections

**Files:**
- Modify: `apssamp.tex:699-707`

- [ ] **Step 1: Replace the static-results placeholder with an introductory paragraph and the wrapping-probability figure.**

Use `figures/perc_prob_vs_p.pdf`, `\label{fig:wrapping_probability}`, and text that treats `p_c=1/2` as the static geometric reference.

- [ ] **Step 2: Replace the renewal-results placeholder with an introductory paragraph and the five-panel dynamic fit figure.**

Use the four MSD/alpha PDFs and `fit_params_Dinf_vs_p_M200_pmax0p500.pdf`, with `\label{fig:dynamic_msd_fit}`. State that the KWW-plus-linear expression is an effective description, not an exact microscopic solution.

- [ ] **Step 3: Add the parameter-comparison figure after the dynamic fit figure.**

Use `figures/comparison_params_vs_p_Dinf_tau1000.pdf` and `\label{fig:fit_parameters}`. Limit interpretation to effective diagnostics because cluster sensitivity will be added later.

- [ ] **Step 4: Verify all four new labels are unique and all target-local graphics are referenced.**

Run: `rg -n '\\label\{fig:(model_schematic|wrapping_probability|dynamic_msd_fit|fit_parameters)\}|\\includegraphics.*figures/' apssamp.tex`

Expected: one occurrence of each label and nine graphics references under `figures/`.

### Task 4: Compile and inspect the manuscript

**Files:**
- Create: `apssamp.pdf` (LaTeX build artifact)

- [ ] **Step 1: Compile the target manuscript with its bibliography.**

Run: `latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex`

Expected: exit code 0 and `apssamp.pdf` created.

- [ ] **Step 2: Inspect LaTeX diagnostics for missing graphics, duplicate labels, and undefined references.**

Run: `rg -n 'LaTeX Error|File .* not found|multiply defined|undefined references' apssamp.log`

Expected: no matches.

- [ ] **Step 3: Render and visually inspect pages containing Model and Results.**

Run: `pdftoppm -f 3 -l 8 -png -r 150 apssamp.pdf /tmp/apssamp-results`

Expected: legible two-column pages with non-overflowing figures and captions.

- [ ] **Step 4: Confirm the source project was not modified.**

Run: `find Diffusion_in_Dynamic_Confinement(2) -type f -mmin -10 -print`

Expected: no source-project files listed.
