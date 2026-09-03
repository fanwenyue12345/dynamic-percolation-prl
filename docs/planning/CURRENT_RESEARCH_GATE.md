# Current Research Gate — Dynamic Percolation Paper II

Last updated: 2026-09-03

This is the short synchronization file for any new Codex / Multica / reviewer task.

## Read this first

Before starting any **new scientific task**, read:

1. `docs/planning/CURRENT_RESEARCH_GATE.md`
2. `docs/planning/PROGRAM_STATE.md`
3. `docs/planning/DECISION_LOG.md`
4. `docs/planning/PRL_dynamic_percolation_todolist.md`
5. `manuscript/supplementary/apssamp_theory_rechecked_detailed.tex` when theory details are relevant.

Do not reinterpret a running task using newer planning. A task already in progress must finish under its original scope and PASS/FAIL criteria.

## What is already validated

- **T001:** static finite-cluster spectral / Green--Kubo foundation.
- **D001:** dynamic PBC trajectory instrumentation and provenance pipeline.
- **T002:** finite-horizon stationary Green--Kubo/MSD reconstruction convention only.

T002 does **not** establish asymptotic `D_infty`, structural memory, escape, or a dynamic transport law.

## Current scientific question

The current working hypothesis is:

> Renewal may restore diffusion because it changes the return-correlation budget that produces localization on a frozen finite cluster. In particular, dynamic renewal may prevent the negative frozen return memory from completing its cancellation of the instantaneous step variance.

This hypothesis is **not yet validated**.

## Current hierarchy

```text
static spectral / return-correlation reference
    ↓
dynamic return-correlation change
    ↓
independent structural-memory discrimination
    ↓
prediction of stationary MSD and D_infty
    ↓
escape cross-validation
```

## Current gate: Gate 2 — independent structural-memory discrimination

Before execution, the next Gate-2 task must pre-register:

- one primary structural observable;
- a renewal-matched null/control;
- the analysis horizon;
- independent-run uncertainty treatment;
- a quantitative acceptance/rejection criterion.

`Q_Lag` is a **candidate proxy only**, not the assumed answer.

Possible fallback candidates may be considered only after the primary pre-registered test fails or leaves a specific ambiguity, e.g.:

- local transition-kernel persistence;
- low-frequency spectral-mode overlap.

## What to measure first

The immediate transport objects are matched stationary correlations:

\[
C_{\rm fr}(\ell),\qquad C_{\rm dyn}(\ell),
\]

and their difference

\[
\Delta C_\ell=C_{\rm dyn}(\ell)-C_{\rm fr}(\ell).
\]

Do not infer asymptotic `D_infty` from the finite-horizon T002 PASS alone.

## Strong mechanism test

Only after an independent structural observable is supported should the project test a closure of the form

\[
C_{\rm dyn}(\ell)\simeq Q_{\rm tr}(\ell)C_{\rm fr}(\ell),
\]

and then ask whether the same independently measured `Q_tr` predicts:

- the dynamic stationary correlation;
- the complete stationary MSD;
- the long-time diffusion coefficient `D_infty`.

The structural quantity must not be inferred from the dynamic MSD and then used to reconstruct the same MSD.

## Escape is a separate cross-check

Escape statistics (`tau_esc`, `ell_esc`, `D_esc`) are a coarse-grained independent validation route. They do not replace the return-memory discrimination test.

## Stop rule

Do not add a new physical observable because it is merely interesting. Add one only to resolve a specific failed test or ambiguity.

## Required pre-task report from any new agent

Before executing a new scientific task, state in 5–10 lines:

1. what is already validated;
2. what remains hypothetical;
3. what the current gate is;
4. how the task advances the gate;
5. what result would falsify or weaken the current hypothesis.

## After each gate

Before starting the next scientific gate:

1. update `PROGRAM_STATE.md`;
2. append the scientific decision to `DECISION_LOG.md`;
3. update this file to point to the new gate.

The repository planning files, not conversational memory, are the authoritative record of project direction.
