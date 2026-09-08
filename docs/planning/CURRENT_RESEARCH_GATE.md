# Current Research Gate — Dynamic Percolation Paper II

Last updated: 2026-09-08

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

## Human-fixed current research scope — 2026-09-07

The authorised production-research range is \(0.30\leq p\leq0.50\). Do not
undertake a new production study above \(p=0.50\), an exhaustive parameter
scan, or a new task merely to make one closure work everywhere. Existing
reference results outside this range remain preserved; small analytical
benchmarks and unit tests remain permitted.

The scope is a boundary, not an all-parameter success requirement. A
prediction may be scientifically useful in a physically motivated subregion if
its assumptions, domain, and failure boundary are stated, provided that the
selection is not post-hoc cherry-picking. If already inspected data select a
method or domain, its confirmation must use data that did not participate in
that selection. \(p=0.50\) remains a possible future critical-endpoint check,
not part of T025-C or an automatically authorised successor. For near-critical
finite periodic systems, report wrapping clusters, non-wrapping clusters, and
the full ensemble separately; do not impose a finite-cluster plateau formula
on an ensemble where it is inapplicable.

The retained target is the mechanism chain: network renewal
\(\to\) transport-relevant structural-memory change
\(\to\) signed-return-correlation cancellation change
\(\to\) dynamic-MSD prediction within an explicitly justified domain.
\(Q_{\rm tr}\) is a candidate descriptive tool, not a formula that must be
rescued with fitted parameters.

## Gate 2 disposition — T023 PASS; T024 and T025 closures INCONCLUSIVE

T022 was the sole authorized fixed-clock local-transition-kernel-persistence
control. Its raw archive, manifest, and deterministic reducer have been
independently verified. The reconstruction controls passed, but both
preregistered anti-ordering fractions were \(0.6395\), which is neither PASS
(\(\geq0.80\)) nor falsification (\(\leq0.20\)). Thus the candidate
structural-to-transport bridge is **INCONCLUSIVE**. It is not a mechanism
confirmation, and it is not a falsification of the candidate.

T023 — **Walker-Centred Structural-Renewal / Return-Memory Discrimination** —
passed its frozen criterion. Independent review verified the tracked 16-record
archive (SHA-256
`bf4cced381610afadcf181db0a0dae1db188698ec14f940a99f7c93475d2a83d`), the
D001 suite (8/8), focused T023 suite (7/7), exact frozen reduction,
reconstruction checks, all eight eligible run IDs at each occupancy, and the
joint-positive run bootstrap fraction \(f_+=1.0000\). At its fixed two
occupancies and \(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\), \(H=256\), a
changed pre-move local transition mask is associated with a less-negative
subsequent return-memory budget than exact-pre-mask matched
attempted-but-unchanged controls.

That narrow finite-horizon association is the full T023 claim. It is not a
lag-resolved \(Q_{\rm tr}\), held-out \(C_{\rm dyn}\)/MSD prediction, unique
causal identification, or evidence for \(D_\infty\). T023 remains frozen; no
T022 extension, new T023 statistic, extra parameter, alternative matching
scheme, flexible fit, or manuscript consolidation is authorised.

T024 has now completed its single preregistered held-out reduction. Its
passive fixed-origin \(Q_{\rm tr}\) was recorded post-renewal/pre-walker and
reduced structurally without opening velocity data; the predictor was fixed as
\(\widehat C_{\rm dyn}=Q_{\rm tr}\overline C_{\rm fr}\), with no fitted
parameter. Independent review verified the immutable 36-record archive
(SHA-256 `10cdf7fc94feca7b696eb5f141193ac5d0bdadb243bdb76ac86740aae6911fbc`),
its 132 payload hashes, held-out-only allowlist (dynamic IDs 107--112 and
frozen IDs 201--206 per occupancy), scorer, and recorder contracts.

The held-out weighted correlation score gives \(f_{\rm pred}=1.000\), so
this precise walker-centred observable has finite-horizon predictive
information for \(C_{\rm dyn}\) relative to the frozen baseline at both
occupancies. But this is not a complete transport prediction: actual
Green--Kubo/direct-MSD reconstruction passes (\(|z|=0.727,1.772\)) while the
predicted Green--Kubo MSD fails badly (\(|z|=17.563,15.326\)). Under the
frozen rule T024 is **INCONCLUSIVE**. It limits the simple fixed-origin
multiplicative closure, not T023 or the broader return-memory mechanism.

T025 then executed that single bounded event-rate-weighted accounting test
with a locked raw packet, development-only \(\delta[m]\), held-out event-only
\(P[r]\), and final velocity-only response access. The provenance sequence
and hashes pass, and the branch's frozen disposition is **INCONCLUSIVE**:
the \(p=0.45\) dynamic direct/Green--Kubo reconstruction gives \(z=2.897>2\).
The discrepancy is technical: its direct MSD/return-budget estimator and
correlation estimator use different finite-record origin windows. In addition,
the final 2,000-draw bootstrap fixes \(P[r]\) instead of resampling
development IDs and recomputing \(\delta[m]\) and \(P[r]\), contrary to the
preregistration. Its residual z-scores therefore do not support a
preregistered physical PASS or FAIL. A separately versioned T025-C correction
has now repaired those technical defects on the already inspected packet: it
uses the three-population nested bootstrap and exact matched-window
displacement-square identity, with all 2,000 draws valid at both occupancies
and a maximum identity residual of \(2.132\times10^{-14}\). The original T025
disposition remains **INCONCLUSIVE**; T025-C is a qualified reanalysis, not a
new blind test.

Its substantive qualified result is p-dependent. The immediate event predictor
is compatible with the signed return budget at \(p=0.30\)
(\(\Delta B-P=2.12629\), \(z=0.294\)), but it leaves a positive \(p=0.45\)
signed-return residual of \(26.51376\) (\(z=5.257\), same sign in every draw).
The separately reported \(H\Delta C_{\rm window}(0)\) is measured input, not
part of the original event-only predictor; its auxiliary use must not be
called an event-accounting PASS.

**Current status:** the history-bit estimator was withdrawn, and its sole
Section-J replacement, T026 ordered-event interaction accounting, has now
completed independent review. The 18-record \(p=0.45\) packet and all 12
contracts passed provenance and accounting review; the 3,461,266-byte raw
archive SHA-256 is
`0f029e1705fc72b1acd186b3fa0ca96eed3285083a68873fce72f212f086862d`.
The authoritative result-only bootstrap correction independently reproduces
the committed JSON byte-for-byte and propagates development, confirmation, and
static run uncertainty without changing raw or velocity data.

T026's preregistered scientific outcome is **INCONCLUSIVE**: the immediate
residual remains positive (17.2233, \(z=6.056\)), but the pair correction does
not materially reduce it (16.7761, \(z=4.791\)); its 95% explained-residual
interval is \([-0.1639,0.2803]\), and the timestamp control is also
non-discriminating. Matched-window identities are exact. This limits only the
tested pair-truncated accounting candidate, not T023's bounded association or
the broader return-memory hypothesis.

The independent quantitative structure--dynamics closure remains **BLOCKING**
for a mechanism-level PRL claim. Do not launch a successor packet, add a fitted
term or parameter, repeat T025-C, expand data, or begin manuscript
consolidation. The program is at a genuine human-direction gate: any new
physical direction requires explicit human approval.

T027 has now completed the authorised existing-data diagnosis of T026. Its
exhaustive E/U/R bookkeeping has an explicit anchored balance
\(\Delta b=T+U_{\rm background}+R+\epsilon_b\), with numerical
\(\epsilon_b=0\), and all 16 masks are supported so the separate support
convention difference is zero. The transfer discrepancy is
\(T-P_{\rm imm}=0.8835\) [-0.4677,2.1991], while the locked pair increment
still leaves \(\Delta S-P_{\rm pair}=16.8526\) [11.6050,22.2076]. The
locally unchanged renewing-network background remains the largest omitted
balance term. This is an algebraic location of missing information, not a
causal identification. No successor event model or physical packet is
authorised; any proposed test remains a human-direction decision.

T028 is the separately human-authorised, capped matched-state
continuation/freezing pilot. Its V2 checkpoint lock retained the original
pre-outcome seeds, origins, weights, and anchored-\(b\) criterion exactly, and
corrected only the stored state to include all 64 walker positions required by
the simulator's unified RNG stream. Every one of the 96 V2 checkpoints replayed
exactly. The primary A--B anchored result is \(-40.1589\)
\([-320.1378,241.5858]\), which is **UNRESOLVED** under the locked criterion.
The exact direct finite-window decomposition distinguishes conditional A--B,
B--C, and A--C components but is not causal closure: its \(S(H)\) estimates
are \(38.5256\) \([29.8098,47.3835]\), \(-14.6820\)
\([-21.4405,-7.9331]\), and \(23.8436\) \([17.9726,29.6772]\), respectively.
T028 does not establish the required quantitative structure--dynamics bridge,
does not support \(D_\infty\) or manuscript consolidation, and authorises no
successor. Any next physical direction is a human decision.

## 2026-09-08 synthesis gate — first prediction target fixed; no study launched

The reviewed non-manuscript T026--T028 records are now canonical. T027 is an
accepted accounting diagnosis only; T028 is technically reproducible, but its
preregistered anchored-\(b(H)\) A--B comparison remains **UNRESOLVED**. These
short `p=.45`, `H=256` conditional diagnostics must not be used as evidence
for the slow-renewal transport crossover.

The selected first predictive anchor is the existing **initial-time**
`p=.380`, `M=200`, `gamma=1`, `tau_bond=10^5` MSD over `10^3<=t<=10^5`, using
the operational quasi-static initial-time curve as reference. The source is
aggregate-only: no run IDs, velocities, bond states, structure, or independent
split exists. It is therefore an observable target but no existing-data
correlation test. The sole proposed future study is recorded in
`experiments/T029_existing_data_synthesis/EVIDENCE_MAP.md`; this is not data
collection authority.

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

## Status of the immediate accounting route

T024 exhausted the first strict no-fit test of

\[
C_{\rm dyn}(\ell)\simeq Q_{\rm tr}(\ell)C_{\rm fr}(\ell).
\]

It succeeds only as a relative, held-out correlation-curve predictor and fails
as a full signed-Green--Kubo/MSD closure. T025-C resolves the earlier technical
ambiguity but not the physics gap: its immediate event response is compatible
with \(p=0.30\)'s signed return budget and insufficient at \(p=0.45\). It
therefore cannot serve as a general closure. The remaining candidate is
path-/history-conditioned return memory, which requires a fresh human-authorised
test; `D_infty` remains untested.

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
