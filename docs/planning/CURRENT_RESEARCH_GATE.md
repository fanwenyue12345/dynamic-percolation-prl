# Current Research Gate — Dynamic Percolation Paper II

Last updated: 2026-09-03

This is the short synchronization file for any new Codex / Multica / reviewer task.

## Read this first

Before starting any **new scientific task**, read:

1. `docs/planning/CURRENT_RESEARCH_GATE.md`
2. `docs/planning/PROGRAM_STATE.md`
3. `docs/planning/DECISION_LOG.md`
4. `docs/planning/SCIENTIFIC_PRAGMATISM_POLICY.md`
5. `docs/planning/PRL_RESEARCH_TEAM_PROTOCOL.md`
6. `docs/planning/PRL_dynamic_percolation_todolist.md`
7. `manuscript/supplementary/apssamp_theory_rechecked_detailed.tex` when theory details are relevant.

`SCIENTIFIC_PRAGMATISM_POLICY.md` governs whether a concern is blocking, claim-limiting, or optional. `PRL_RESEARCH_TEAM_PROTOCOL.md` governs how the Research Lead, theory, simulation, analysis, reviewer, and manuscript subteams interact.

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

## Gate 2 disposition — T023 authorised and preregistered

T022 was the sole authorized fixed-clock local-transition-kernel-persistence
control. Its raw archive, manifest, and deterministic reducer have been
independently verified. The reconstruction controls passed, but both
preregistered anti-ordering fractions were \(0.6395\), which is neither PASS
(\(\geq0.80\)) nor falsification (\(\leq0.20\)). Thus the candidate
structural-to-transport bridge is **INCONCLUSIVE**. It is not a mechanism
confirmation, and it is not a falsification of the candidate.

The researcher has authorised exactly one physically distinct follow-up:
**T023 — Walker-Centred Structural-Renewal / Return-Memory Discrimination**.
Its Stage-A audit established that existing records cannot reconstruct the
event; a passive, source-invariant event recorder is therefore necessary. The
frozen design is at
`experiments/T023_walker_centered_structural_renewal_return_memory/PREREGISTRATION.md`.
It permits only `M=100`, `gamma=1`, `tau_bond=50`, and `p=0.30,0.45`, and tests
whether a tagged walker's pre-move local transition mask changes across renewal
predict a less-negative future return-memory budget than matched
attempted-but-unchanged controls. No T022 extension, extra parameter,
alternative matching scheme, flexible kernel, or manuscript consolidation is
authorised.

## Manuscript-level target mechanism chain

The whole Paper-II story should be kept organized around the following causal chain:

```text
microscopic bond renewal
    ↓
transport-relevant memory is modified
    ↓
frozen return-correlation cancellation becomes incomplete
    ↓
structural release / successful walker escape becomes possible
    ↓
repeated escape / renewal cycles accumulate
    ↓
long-time diffusion
```

Equivalently, the paper aims to connect four levels without skipping a link:

```text
microscopic rule
    → mathematical transport memory
    → walker-centred structural reorganization / escape
    → macroscopic MSD and diffusion
```

This is the **target mechanism chain**, not a completed conclusion. Each arrow must be tested independently. In particular:

- `bond renewal → transport-memory change` is tested through matched static/dynamic return correlations;
- `transport-memory change → incomplete cancellation` is tested through the Green--Kubo correlation budget;
- `incomplete cancellation / structural renewal → successful escape` requires event-resolved walker-centred data;
- `escape cycles → long-time diffusion` requires an independent comparison of escape-based transport and the asymptotic MSD coefficient.

The Green--Kubo route and the escape route are complementary. Escape must not be inserted as a proven intermediate until the event-resolved test passes, and escape statistics do not replace the return-memory test.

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

The hierarchy above is the **validation order**. The manuscript-level causal chain above is the **physical story we are trying to establish**. These are intentionally distinguished so that the agent does not assume the causal story before it has been tested.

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

The intended final cross-check, if the event decomposition is supported, is:

\[
D_{\rm esc}\stackrel{?}{\simeq}D_\infty,
\]

with inter-escape correlations included if they are not negligible.

## Scientific pragmatism rule

Do not add work simply because an additional check is possible.

Every new concern must be classified as:

```text
MUST FIX
CLAIM-LIMITING / DISCUSS
OPTIONAL / FUTURE WORK
```

Only `MUST FIX` items automatically block a gate. A `MUST FIX` item must identify a central manuscript claim that would materially fail if the concern is real.

The governing question is:

> Would failure of this additional test materially change the main physical conclusion or the claims we intend to publish?

If the answer is no, record it as optional rather than expanding the current gate.

## Stop rule

Do not add a new physical observable because it is merely interesting. Add one only to resolve a specific failed test or ambiguity.

A validated result should not be reopened only because a more elaborate or more conservative method can be imagined; reopening requires concrete new evidence, a scope mismatch, or a mechanism-threatening issue.

## Required pre-task report from any new agent

Before executing a new scientific task, state in 5–10 lines:

1. what is already validated;
2. what remains hypothetical;
3. what the current gate is;
4. how the task advances the gate;
5. what result would falsify or weaken the current hypothesis.

## Required reviewer output

Any PRL reviewer / research-reviewer task must separate its output into:

```text
1. CENTRAL CLAIM UNDER REVIEW
2. MUST FIX
3. CLAIM-LIMITING / DISCUSS
4. OPTIONAL / FUTURE WORK
5. WHAT WOULD ACTUALLY FALSIFY THE CLAIM
6. RECOMMENDED DECISION: PASS / PASS WITH QUALIFICATION / FAIL
```

The reviewer team should challenge the central inference, not optimize for removing every imperfection.

## After each gate

Before starting the next scientific gate:

1. update `PROGRAM_STATE.md`;
2. append the scientific decision to `DECISION_LOG.md`;
3. update this file to point to the new gate.

The repository planning files, not conversational memory, are the authoritative record of project direction.
