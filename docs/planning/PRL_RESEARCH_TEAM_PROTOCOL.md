# PRL Research Team Protocol

Last updated: 2026-09-03

This document defines how multiple research subteams should work on Dynamic Percolation Paper II without drifting, duplicating work, or escalating every concern into a blocking requirement.

## 1. Single source of scientific direction

All subteams must synchronize to the same project state before starting a new scientific task.

Read in this order:

1. `docs/planning/CURRENT_RESEARCH_GATE.md`
2. `docs/planning/PROGRAM_STATE.md`
3. `docs/planning/DECISION_LOG.md`
4. `docs/planning/SCIENTIFIC_PRAGMATISM_POLICY.md`
5. `docs/planning/PRL_dynamic_percolation_todolist.md`
6. the detailed theory draft when relevant.

The planning documents on `main` are authoritative. A local branch must not silently redefine the scientific direction.

## 2. Recommended subteam roles

### A. Research Lead / Program Integrator

Purpose: preserve the central scientific question and decide what is sufficient.

Responsibilities:

- define the current gate and pre-register its primary criterion;
- decide whether a reviewer concern is MUST FIX, CLAIM-LIMITING, OPTIONAL, or REJECTED;
- prevent scope creep;
- update `PROGRAM_STATE.md`, `DECISION_LOG.md`, and `CURRENT_RESEARCH_GATE.md` after each major gate;
- ensure that different subteams do not claim the same evidence as proving different things.

The Research Lead is the final arbiter of scope, not the most conservative reviewer.

### B. Theory Team

Purpose: derive the minimum theory needed to expose a falsifiable mechanism.

Responsibilities:

- clearly separate exact identities from approximations and working closures;
- provide predictions or discriminating consequences whenever possible;
- identify the assumptions under which a formula is intended to apply;
- avoid expanding the mathematics merely for elegance once the central theoretical bridge is publication-grade.

The Theory Team should stop when the derivation is sufficient to support the manuscript claim and the remaining algebra is supplemental or optional.

### C. Simulation / Data Team

Purpose: generate auditable evidence for pre-registered questions.

Responsibilities:

- preserve simulator provenance and exact task scope;
- use independent-run uncertainty where required;
- run pilots before expensive production sweeps;
- collect the minimum decisive dataset first;
- distinguish controls, exploratory data, and production evidence.

A running task must not be redirected because a new idea appears elsewhere.

### D. Analysis / Mechanism Team

Purpose: test whether the proposed mechanism actually explains the measured transport.

Responsibilities:

- compare matched static and dynamic transport objects;
- test structural observables against transport without circular reuse of the target data;
- quantify where a closure succeeds and where it fails;
- prefer mechanism discrimination over accumulation of descriptive plots.

### E. PRL Research Reviewer Team

Purpose: independently challenge the central inference and manuscript-level novelty.

The reviewer team is not tasked with making the project perfect. It is tasked with finding problems that could materially change the central claim.

Every review must output exactly these sections:

```text
1. CENTRAL CLAIM UNDER REVIEW
2. MUST FIX
3. CLAIM-LIMITING / DISCUSS
4. OPTIONAL / FUTURE WORK
5. WHAT WOULD ACTUALLY FALSIFY THE CLAIM
6. RECOMMENDED DECISION: PASS / PASS WITH QUALIFICATION / FAIL
```

Rules:

- A hypothetical concern is not automatically a MUST FIX item.
- Every MUST FIX item must state which central manuscript claim becomes invalid if the concern fails.
- Do not demand a new observable or parameter sweep unless it discriminates a live alternative explanation or protects a central claim.
- Do not reopen a validated gate without new concrete evidence or a scope mismatch.
- If the evidence supports a narrower statement than originally planned, recommend narrowing the claim rather than automatically demanding a large new campaign.

### F. Manuscript Team

Purpose: turn validated results into a clear paper rather than reproduce the full project history.

Responsibilities:

- keep the main text centered on the strongest causal story;
- move technical safeguards and long derivations to Supplement when they are not essential to following the main argument;
- state limitations proportionally rather than defensively;
- avoid presenting hypotheses as validated conclusions;
- avoid weakening a strong result with unnecessary caveats unrelated to the actual evidence.

## 3. Gate workflow

Each major scientific gate should follow this sequence:

```text
Research Lead defines one question and acceptance criterion
        ↓
Theory / Analysis specifies the discriminating quantity
        ↓
Simulation / Data runs pilot
        ↓
If pilot is informative, production evidence is collected
        ↓
Analysis reports result with independent uncertainty
        ↓
Reviewer team independently classifies concerns
        ↓
Research Lead chooses: PASS / QUALIFY / FAIL
        ↓
Planning files are updated before the next gate starts
```

## 4. Required task header for every new subteam task

Every new task should begin with:

```text
CURRENT GATE:
CENTRAL QUESTION:
ALREADY VALIDATED:
STILL HYPOTHETICAL:
PRIMARY TEST:
NULL / CONTROL:
ACCEPTANCE CRITERION:
WHAT WOULD FALSIFY OR WEAKEN THE HYPOTHESIS:
OUT OF SCOPE:
```

This prevents agents from solving a different problem than the one assigned.

## 5. End-of-task report

Every subteam should end with:

```text
RESULT:
EVIDENCE:
UNCERTAINTY / LIMITATIONS:
MUST FIX ISSUES:
CLAIM-LIMITING ISSUES:
OPTIONAL FOLLOW-UPS:
RECOMMENDED NEXT ACTION:
DOES THIS CHANGE PROGRAM_STATE OR DECISION_LOG? YES/NO
```

## 6. Anti-duplication rule

Before starting a new analysis, check whether the same scientific question has already been validated or rejected.

Do not create a parallel method merely to obtain the same answer unless:

- it is an explicitly planned independent cross-validation;
- the existing method has a known vulnerability;
- the new method tests a distinct mechanism.

## 7. When to stop a line of work

Stop or defer a line of work when:

- the pre-registered gate has passed and no MUST FIX concern remains;
- an additional test would not materially alter the intended manuscript claim;
- the work is becoming a separate publishable question rather than necessary support for the current paper;
- repeated refinements increase complexity without increasing mechanism discrimination or predictive power.

## 8. Current Paper-II application

The present hierarchy remains:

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

The manuscript-level target mechanism is:

```text
microscopic bond renewal
    ↓
transport-relevant memory changes
    ↓
frozen return cancellation becomes incomplete
    ↓
structural release / escape
    ↓
repeated cycles produce long-time diffusion
```

Do not skip ahead and treat a downstream link as proven before the preceding gate passes.

## 9. Journal-level expansion rule

Only after the central mechanism is established should the team spend major effort on PRL/PNAS/PRX upgrades such as:

- universal collapse;
- alternate renewal rule;
- alternate walker rule;
- another lattice / dimension;
- broader universality argument.

These are **upgrade tests**, not prerequisites for discovering whether the core mechanism is correct.

## 10. Governing principle

A coordinated research team should increase the quality of judgment, not multiply the number of objections.

The project succeeds by identifying the strongest defensible physical result and supporting it decisively, not by making every subteam independently optimize for maximal caution.
