# PBC Dynamic-Lattice Model Restructure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Recast the manuscript Model as a compact PBC dynamic bond-percolation model while retaining all established definitions and moving cluster/escape quantities into a clearly named analysis-observables layer.

**Architecture:** The physical dynamics are presented in causal order: periodic geometry and equilibrium bond ensemble, local heat-bath renewal, then the degree-normalized walker.  The cluster-resolved quantities remain in the same source file and retain all labels, but are grouped after the physical model under an `Analysis observables` section so that they read as diagnostics rather than microscopic rules.  Existing theory subsections remain unchanged in content and follow the new Model/analysis definition block.

**Tech Stack:** LaTeX (`revtex4-2`), `latexmk`, Poppler (`pdftoppm`, `pdfinfo`).

---

### Task 1: Reframe the physical PBC dynamic-lattice model

**Files:**
- Modify: `/Users/fanwenyue/Desktop/From_Static_Cluster_Geometry_to_Dynamic_Escape_in_Renewing_Percolation_Networks/apssamp.tex:264-470`
- Verify: `/Users/fanwenyue/Desktop/From_Static_Cluster_Geometry_to_Dynamic_Escape_in_Renewing_Percolation_Networks/apssamp.pdf`

- [x] **Step 1: Replace the Model opening with a focused causal statement**

  Begin the section by stating that the manuscript studies a two-dimensional square lattice with PBC only, and that each simulation step consists of renewal followed by a walker displacement.  Preserve the existing definitions and labels for `N_b=2M^2`, `b_{ij}`, `p`, and `p_c=1/2`.

- [x] **Step 2: Rewrite the renewal subsection around the local heat-bath mechanism**

  Retain `K_t\sim\operatorname{Poisson}(N_b/\tau_{\mathrm{bond}})`, uniform sampling with replacement, the Bernoulli redraw rule, `P_{\mathrm{flip}}=2p(1-p)`, and the pre-/post-renewal configurations.  Make the distinction explicit: `\tau_{\mathrm{bond}}` controls update attempts, while cluster renewal and successful escape are emergent times defined later.

- [x] **Step 3: Rewrite the walker subsection as the final microscopic rule**

  Keep the open-neighbour set, degree `k_i`, degree-normalized transition probability, and isolated-site waiting rule.  State that unwrapped coordinates are used under PBC and that the walker always acts on `\mathbf b_t^+` after renewal.

### Task 2: Separate analysis observables from microscopic dynamics

**Files:**
- Modify: `/Users/fanwenyue/Desktop/From_Static_Cluster_Geometry_to_Dynamic_Escape_in_Renewing_Percolation_Networks/apssamp.tex:472-967`

- [x] **Step 1: Add an `Analysis observables` section after the walker model**

  Insert `\section{Analysis observables}` after the model schematic.  Add a two-sentence bridge explaining that the following quantities are measurements of static geometry, local reorganization, and transport; they do not modify the update rule.

- [x] **Step 2: Retitle the three existing observable subsections without changing their labels or equations**

  Change `Static cluster observables` to `Frozen-cluster geometry`, `Walker-centred cluster renewal` to `Walker-accessible cluster reorganization`, and `Transport observables` to `Transport diagnostics`.  Preserve all equation labels and all references so existing Results/Theory links remain valid.

- [x] **Step 3: Add transitions that define the analytical role of each group**

  Before the cluster geometry definitions, state that finite non-wrapping clusters define the frozen confinement reference.  Before the renewal metrics, state that pre-/post-update clusters are evaluated at the same walker anchor.  Before transport metrics, state that the MSD is the macroscopic consequence to be related to those structural diagnostics.

### Task 3: Preserve theory structure and validate the manuscript

**Files:**
- Modify: `/Users/fanwenyue/Desktop/From_Static_Cluster_Geometry_to_Dynamic_Escape_in_Renewing_Percolation_Networks/apssamp.tex:968-1201` only if cross-section wording needs correction
- Verify: `/Users/fanwenyue/Desktop/From_Static_Cluster_Geometry_to_Dynamic_Escape_in_Renewing_Percolation_Networks/apssamp.pdf`

- [x] **Step 1: Check section transitions into projected dynamics and frozen-cluster theory**

  Ensure the existing projected-dynamics and confined-exploration subsections remain theory, and update only connecting prose if it still calls an analysis observable a microscopic model rule.

- [x] **Step 2: Compile the complete manuscript**

  Run:

  ```bash
  latexmk -pdf -interaction=nonstopmode -halt-on-error apssamp.tex
  ```

  Expected: exit code `0`; no `LaTeX Error`, `Undefined control sequence`, or undefined-reference warning introduced by the restructure.

- [x] **Step 3: Render and inspect the Model/Analysis transition pages**

  Run:

  ```bash
  pdftoppm -png -r 180 -f 3 -l 7 apssamp.pdf /private/tmp/apssamp-model/page
  ```

  Inspect the rendered pages for readable section hierarchy, correct figure placement, and uninterrupted equation numbering.

## Self-review

- [x] All microscopic rules remain in the three PBC dynamic-model subsections.
- [x] Cluster and escape quantities are explicitly presented as observables, not update rules.
- [x] Equation and figure labels used by Results and Theory are preserved.
- [x] Compilation and visual inspection evidence are recorded before completion.
