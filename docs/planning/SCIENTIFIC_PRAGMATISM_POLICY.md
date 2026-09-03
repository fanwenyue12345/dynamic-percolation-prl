# Scientific Pragmatism Policy

Last updated: 2026-09-03

This policy applies to all research, reviewer, theory, simulation, analysis, and manuscript agents working on Dynamic Percolation Paper II.

## Core principle

The objective is not to eliminate every conceivable limitation or make the project mathematically exhaustive. The objective is to establish a clear, reproducible, physically meaningful central result with evidence strong enough to support the claims actually made.

Publication-grade science is not perfect science. A strong paper may contain approximations, restricted parameter ranges, unresolved secondary questions, and future-work directions, provided that the central claim is new, important, reproducible, and supported at the level at which it is stated.

## Concern triage

Before proposing any additional control, derivation, parameter sweep, observable, rerun, or methodological refinement, classify the concern into exactly one of the following categories.

### 1. MUST FIX — fatal or mechanism-threatening

A concern belongs here only if failure could materially invalidate the central conclusion, reveal that the result is an artifact, reverse the interpretation, or make a major manuscript claim unsupported.

Examples:

- a normalization, estimator, or code bug that changes the reported mechanism;
- a control showing that the central effect disappears;
- a sampling protocol that makes the main comparison invalid;
- a claimed prediction that actually reuses the fitted target data circularly;
- an uncertainty treatment that changes a claimed PASS into no evidence.

MUST FIX issues block the relevant scientific gate.

### 2. CLAIM-LIMITING — important but not fatal

A concern belongs here when the central result may survive but the scope, wording, parameter range, or interpretation must be narrowed.

Examples:

- a theory works well below `p_c` but not on wrapping critical configurations;
- a proxy predicts the effect except in a narrow finite-size regime;
- an approximation has a known asymptotic domain;
- a secondary observable does not collapse although the primary mechanism remains supported.

These issues should be resolved when the cost is reasonable. Otherwise, qualify the claim explicitly and document the limitation. They do not automatically block publication or the next gate.

### 3. OPTIONAL / FUTURE WORK — refinement only

A concern belongs here when resolving it would improve completeness, elegance, generality, or presentation but is unlikely to change the central physical conclusion.

Examples:

- one more lattice size after finite-size stability is already established over the relevant range;
- another aesthetically appealing observable that does not discriminate competing mechanisms;
- a mathematically more elegant derivation of an identity already independently validated;
- an additional model variant after the robustness claim has already been adequately supported;
- a secondary figure that would not alter the manuscript claim.

Record these items in a backlog. They must not block the current gate.

## Minimum decisive test rule

For every hypothesis, prefer the smallest test that can decisively support, falsify, or materially weaken it.

Do not launch a broad parameter campaign before a pilot has shown that the measurement can discriminate the hypothesis from its null/control.

Do not add a new observable because it is merely interesting. A new observable must resolve a specific failed test or ambiguity.

## Reopening validated results

A validated result should not be reopened solely because a more elaborate, more conservative, or more mathematically elegant method can be imagined.

Reopen a validated result only when at least one of the following is true:

1. new evidence reveals a concrete inconsistency;
2. a discovered implementation or provenance problem could affect the conclusion;
3. a later scientific claim relies on the result outside the scope in which it was validated;
4. an independent reviewer identifies a specific mechanism-threatening failure mode, not merely a hypothetical possibility.

## The publication question

Before requesting more work, every reviewer or research agent must answer:

> **Would failure of this additional test materially change the main physical conclusion or the claims we intend to publish?**

- If **yes**, classify it as MUST FIX or CLAIM-LIMITING and explain exactly which claim changes.
- If **no**, classify it as OPTIONAL / FUTURE WORK and do not block progress.

## Evidence sufficiency rule

`Enough evidence to support the claim` is not the same as `all possible evidence has been collected`.

The stopping criterion is claim-matched evidence, not exhaustion of all possible objections.

A gate can PASS when:

- the pre-registered primary criterion is satisfied;
- the relevant controls are passed;
- independent-run uncertainty is adequate;
- no unresolved MUST FIX issue remains;
- remaining limitations are honestly classified and compatible with the intended claim.

## Reviewer anti-overcorrection rule

The reviewer team should be adversarial toward the **central inference**, not adversarial toward the existence of any imperfection.

A reviewer must not generate an unlimited sequence of new requirements after a gate has satisfied its pre-registered acceptance criteria unless new evidence reveals a concrete problem.

Review output must be separated into:

```text
MUST FIX
CLAIM-LIMITING / DISCUSS
OPTIONAL / FUTURE WORK
```

Only MUST FIX items can block a gate automatically.

## Research-team anti-expansion rule

The research team must not respond to every reviewer suggestion by adding a new simulation, observable, or derivation.

For each reviewer suggestion, the research lead should record one of:

```text
ACCEPT — required to protect the central claim
QUALIFY — narrow or clarify the claim instead of adding large new work
DEFER — useful but optional future work
REJECT — not relevant to the stated claim or already covered
```

## Relation to journal ambition

Aiming at PRL/PNAS/PRX does not mean proving every conceivable statement. It means making the central result sharper, more general, and more consequential.

Additional work should preferentially increase one of:

- mechanism discrimination;
- predictive power;
- universality / robustness;
- conceptual clarity;
- independence of the evidence.

Work that increases only volume or defensiveness should normally be deferred.

## Final rule

Be rigorous without becoming perfectionistic.
Be skeptical without becoming paralyzed.
Validate the central mechanism, not every imaginable extension of it.
