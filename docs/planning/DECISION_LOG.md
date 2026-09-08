# PRL Research Decision Log

This file records major scientific decisions and changes of research direction.

For each major decision record:

- Date
- Related task ID
- Previous hypothesis
- New evidence
- Interpretation
- Decision
- New direction
- PRL implication

Do not delete previous decisions when the research direction changes.

## 2026-09-01 — D001 instrumentation PASS; advance to the T002 gate

- **Related task ID:** D001 / WENY-14
- **Previous hypothesis:** An opt-in recorder can expose compact contiguous walker velocities while leaving the audited dynamic PBC simulator's stochastic dynamics and legacy outputs unchanged.
- **New evidence:** The corrected source was independently audited at `333e934e541a2237f3b588855e7ddd908a13c42e`. Its repository-local immutable legacy reference is SHA256-gated (`920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`), and the full D001 regression passed 6/6 tests: disabled/enabled recorder legacy-output invariance, writer/reader integrity, seed behavior, and exact static control. At production `gamma=1`, selected updates are correctly documented as Bernoulli-redraw-equivalent; static and tau=100 pilot conditions are correctly documented as paired common-random-number controls.
- **Interpretation:** D001 validates simulator provenance and trajectory instrumentation. It is not evidence for any dynamic transport law, diffusion coefficient, Green--Kubo relation, escape process, or structural-memory mechanism.
- **Decision:** Integrate the audited D001 source and treat it solely as the data-collection pipeline for the next gate.
- **New direction:** Execute T002 with statistically adequate independent run IDs; compare stationary velocity correlations, direct MSD, Green--Kubo reconstruction, and static/dynamic return correlations before structural-memory observables are introduced.
- **PRL implication:** No D001 scientific claim enters the manuscript. Any T002 production trajectory must embed an immutable simulator source identifier through `D001_SOURCE_CODE_ID` (Git commit or full source hash); `unversioned-build` metadata is not acceptable for production evidence.

## 2026-09-01 — T002 scoped PASS; Gate 2 may be separately designed

- **Related task ID:** T002 / WENY-14
- **Previous hypothesis:** The stationary dynamic velocity-correlation and direct-MSD pipeline could support an auditable finite-time Green--Kubo comparison, but static bipartite parity required a regularization choice before any common-condition comparison was interpretable.
- **New evidence:** The independently reviewed T002 branch passed at `86c7e4e91fa1197c05a07c79671638917b50ee50`. For eight independent run IDs per condition, the Fejer finite-time reconstruction \(D_F(256)\) was paired only with \(\mathrm{MSD}_{\rm direct}(256)/(4\cdot256)\), giving paired \(z=0.710\) for the frozen-network control, \(0.350\) for \(\tau_{\rm bond}=100\), and \(0.592\) for \(\tau_{\rm bond}=10\). The all-condition per-run table contains 24 pairs. The raw cutoff and 128--256 MSD slope remain diagnostic-only fields.
- **Interpretation:** This validates a finite-horizon Green--Kubo/MSD reconstruction convention, including the frozen-network parity-sensitive control. It is not a zero-frequency Green--Kubo limit and does not establish \(D_\infty\), a nonzero static diffusion constant, or asymptotic dynamic diffusion.
- **Decision:** Integrate T002 as a scoped finite-time transport-validation PASS. Do not infer escape, topology change, structural memory, or any asymptotic diffusion result from this decision.
- **New direction:** Gate 2 is ready for a separately scoped independent structural-memory discrimination test. Before execution, pre-register the structural observable, renewal-matched null/control, time horizon, independent-run uncertainty treatment, and acceptance criterion.
- **PRL implication:** The current manuscript program may cite only the finite-time reconstruction validation. No \(D_\infty\) or structural-memory claim is supported by T002 alone.

## 2026-09-03 — Lock the return-memory mechanism as the working scientific direction

- **Related task ID:** Program-level checkpoint before Gate 2.
- **Previous hypothesis / risk:** The project contained several plausible but partially overlapping narratives: accessible-cluster Jaccard renewal, escape events, renewal-window models, empirical confined-plus-linear MSD fits, and the newer Green--Kubo return-memory picture. Continuing to add observables risked letting different agents pursue locally interesting analyses without a single falsifiable scientific hierarchy.
- **New evidence:** T001 has validated the static finite-cluster spectral / Green--Kubo foundation, and T002 has validated only a finite-horizon Green--Kubo/MSD reconstruction convention. The detailed working theory now separates exact identities from testable closures and shows that the central dynamic question can be posed as a change in the return-correlation budget between matched frozen and renewing references. No structural-memory proxy or escape mechanism has yet been validated.
- **Interpretation:** The strongest current route is not to assume Jaccard, escape, or a phenomenological MSD decomposition as the answer. The program should first establish how renewal changes matched stationary return correlations; only then should it test whether an independently measured structural observable explains that change.
- **Decision:** Lock the working hierarchy as
  \[
  \text{static spectral / return-correlation reference}
  \rightarrow
  \text{dynamic return-correlation change}
  \rightarrow
  \text{independent structural-memory discrimination}
  \rightarrow
  \text{MSD and }D_\infty\text{ prediction}
  \rightarrow
  \text{escape cross-validation}.
  \]
  The physical hypothesis that renewal restores diffusion by preventing completion of the frozen negative return-correlation cancellation remains explicitly **unvalidated** until Gate-2 evidence supports it.
- **New direction:** Pre-register one structural-memory observable and a renewal-matched null/control before Gate 2. `Q_Lag` is a candidate only; local transition-kernel persistence or low-frequency mode overlap are fallback candidates if the first pre-registered observable fails. Escape statistics remain an independent coarse-grained cross-check rather than the primary mechanism test.
- **Stop rule:** Do not add new physical observables merely because they are interesting. A new observable must resolve a specific failed test or ambiguity created by the current gate.
- **Agent synchronization:** Before any new scientific task, read `CURRENT_RESEARCH_GATE.md`, `PROGRAM_STATE.md`, `DECISION_LOG.md`, and the PRL roadmap. A task already in progress must finish under its original hypothesis, protocol, and acceptance criteria; updated planning must not retroactively change a running task.
- **PRL implication:** A PRL-level claim requires more than event statistics. The decisive upgrade would be an independently measured structural-memory quantity that predicts the dynamic correlation budget, the stationary MSD, and ultimately \(D_\infty\) across multiple parameters without fitting an independent long-time linear channel. Collapse / robustness tests come only after the central mechanism survives this discrimination gate.

## 2026-09-03 — T022 fixed-clock structural-memory control INCONCLUSIVE; pause for direction decision

- **Related task ID:** T022 / WENY-17.
- **Previous hypothesis:** At fixed microscopic renewal clock, independently measured local transition-kernel persistence anti-orders with the matched frozen-to-dynamic finite transport release, thereby resolving the T003 common-clock ambiguity.
- **New evidence:** The frozen packet contains static and dynamic conditions at \(p=0.30,0.45\), eight independent runs each, with no extra parameter, fit, or diagnostic. All four direct/Green--Kubo reconstructions satisfy \(|z|\leq2\). Dynamic \(t_{\rm struct}=(42,41)\), \(\Delta M=(14.9218,32.9880)\), and \(W=(14.7708,32.2627)\), but both 2,000-resample joint anti-ordering fractions equal \(0.6395\). The committed raw archive SHA-256 is `951ee4f9ec21a332953bdeba29dda5c42b360665cfc8b20e96923e7b0f35620f`; independent archive verification and a clean temporary reduction reproduce the committed `RESULTS.json` exactly.
- **Interpretation:** The sign is compatible with the candidate but does not pass the preregistered \(0.80\) standard; nor does it meet the \(0.20\) falsification rule. T022 is therefore inconclusive, not positive evidence for a non-circular structural-to-transport mechanism and not a reason to introduce a more flexible clock/kernel closure.
- **Decision:** Preserve T022 as an auditable negative/inconclusive gate result. Do not add a post-hoc replication, occupancy, observable, or fit automatically. Manuscript integration for the mechanism claim remains paused.
- **New direction:** Raise a human research-direction gate: authorize one explicitly bounded new discrimination design, if scientifically justified, or accept a PRL no-go for the current mechanism target and decide whether to narrow/redirect the project.
- **PRL implication:** The validated foundations and the T003/T017--T021 diagnostics remain useful, but the present evidence does not support the required predictive bridge to dynamic transport, an asymptotic \(D_\infty\) claim, or PRL manuscript consolidation around that mechanism.

## 2026-09-04 — T023 walker-centred discrimination authorised after T022

- **Related task ID:** T023 / WENY-17.
- **Previous hypothesis:** Fixed-probe scalar local-kernel persistence could be the independent transport-relevant structural variable at fixed renewal clock.
- **New evidence:** T022's immutable packet is inconclusive under its frozen rule; its fixed-probe scalar time has insufficient discrimination at fixed \(\tau_{\rm bond}\). The Stage-A audit then established that no T010, T022, or D001 record contains both a tagged walker's same-step periodic location and its pre/post-renewal local kernel, although T022/D001 retain contiguous velocities.
- **Interpretation:** T022 does not falsify the broader return-memory mechanism. It specifically weakens the fixed-probe scalar variable. The missing information is walker-centred structural change experienced immediately before a move.
- **Decision:** The human authorised exactly one new bounded test. The reviewer has preregistered T023's sole event, matched unchanged-kernel control, finite-horizon return-budget response, run-level bootstrap rule, two permitted occupancies, and source-invariance gate. No additional T022 analysis or automatic expansion is allowed.
- **New direction:** Implement and validate only the passive T023 event recorder; run an excluded event-count/schema preflight before its frozen production packet. A PASS may motivate a later held-out walker-centred \(Q_{\rm tr}\) gate; a FAIL or INCONCLUSIVE outcome returns to a human decision gate.
- **PRL implication:** T023 can supply the missing, non-circular walker-centred structural-to-return-memory link. Until it passes, no predictive transport closure, \(D_\infty\), or mechanism-level PRL claim is justified.

## 2026-09-04 — T023 PASS; advance only to a held-out \(Q_{\rm tr}\) design audit

- **Related task ID:** T023 / WENY-17.
- **Previous hypothesis:** A renewal step that changes the tagged walker's
  locally available transition mask should be associated with a less-negative
  subsequent return-memory budget than a same-mask attempted-renewal control.
- **New evidence:** Independent review reran the full D001 source-invariance
  suite (8/8) and focused T023 suite (7/7), verified the immutable 16-record
  production archive SHA-256
  `bf4cced381610afadcf181db0a0dae1db188698ec14f940a99f7c93475d2a83d`,
  regenerated the frozen results exactly, confirmed eight eligible run IDs at
  each of \(p=0.30,0.45\), and confirmed both reconstruction z-scores satisfy
  the preregistered bound. The fixed 2,000-draw run-level joint-positive
  fraction is \(1.0000\).
- **Interpretation:** At the fixed T023 conditions \(M=100\), \(\gamma=1\),
  \(\tau_{\rm bond}=50\), and \(H=256\), the outcome-independent local
  mask-change label is associated with a less-negative future return-memory
  budget than exact-pre-mask matched attempted-but-unchanged controls. This is
  a quantitatively non-circular finite-horizon association. The secondary
  direct contrast is mixed and non-decisive.
- **Decision:** Record T023 as a frozen Gate-2 PASS with the claim above. Do
  not reopen, extend, or reinterpret it. Do not claim a lag-resolved transport
  kernel, held-out transport prediction, unique causality, or \(D_\infty\).
- **New direction:** Conduct only a read-only T024 Stage-A capability audit
  and reviewer-facing preregistration proposal for a structural, lag-resolved
  walker-centred \(Q_{\rm tr}\) that would predict held-out run-level
  \(C_{\rm dyn}\) and finite-horizon MSD. A new recorded packet is required;
  existing T023 records lack the fixed-origin lag history, independent static
  reference, and genuine holdout needed for this test.
- **PRL implication:** T023 supports the local structure--return-memory link,
  but a predictive held-out closure remains BLOCKING for a mechanism-level PRL
  claim. Size/renewal-time robustness is strengthening only after that test;
  broad scans remain optional.

## 2026-09-04 — T024 held-out fixed-origin \(Q_{\rm tr}\) closure INCONCLUSIVE

- **Related task ID:** T024 / WENY-17.
- **Previous hypothesis:** The passive, walker-centred fixed-origin
  transition-kernel overlap can supply a no-fit multiplicative closure,
  \(\widehat C_{\rm dyn}(\ell)=Q_{\rm tr}(\ell)C_{\rm fr}(\ell)\), that
  predicts both held-out dynamic correlations and the matching finite-horizon
  Green--Kubo MSD.
- **New evidence:** Independent review verified the preregistration, the
  post-renewal/pre-walker recorder phase, legacy-byte invariance, structural-only
  reducer, frozen scoring logic, and all one-shot/allowlist contracts (21
  focused tests passed). The 36-record raw archive SHA-256 is
  `10cdf7fc94feca7b696eb5f141193ac5d0bdadb243bdb76ac86740aae6911fbc`; its
  132-payload hash manifest matches the immutable archive. The sole reduction
  uses only dynamic IDs 107--112 and frozen IDs 201--206 at each occupancy.
  The frozen 2,000-draw paired run-ID fraction is \(f_{\rm pred}=1.000\).
  Actual Green--Kubo/direct-MSD reconstruction passes at \(p=0.30,0.45\)
  with \(|z|=0.727,1.772\), whereas predicted-Green--Kubo/direct-MSD gives
  \(|z|=17.563,15.326\).
- **Interpretation:** \(f_{\rm pred}=1.000\) is a real, finite-horizon
  held-out result: this independently measured structural curve contains
  predictive information about \(C_{\rm dyn}\) relative to the frozen
  baseline under the frozen weighted score. It does not establish a prediction
  of the signed correlation integral or MSD. The large predicted-MSD z values
  cannot be attributed to a failure of the actual response reconstruction.
  They limit the fixed-origin multiplicative representation, whose implicit
  factorisation omits the moving walker's path-conditioned coupling to renewed
  local transition kernels. They neither overturn T023's event-conditioned
  association nor falsify the broader return-memory mechanism.
- **Decision:** The frozen disposition is **INCONCLUSIVE**, not PASS and not
  a post-hoc FAIL. Preserve the positive correlation-prediction result and the
  failed full-MSD closure together; do not rerun, rescore, re-threshold,
  redefine \(Q_{\rm tr}\), add data, launch a successor, or start manuscript
  consolidation.
- **New direction:** A human decision is required before any further packet.
  The one bounded candidate is a preregistered held-out event-rate-weighted
  Green--Kubo accounting test: determine whether the T023 changed-mask versus
  exact matched-control conditional return-budget difference quantitatively
  accounts for the dynamic--frozen finite-horizon correlation budget and direct
  MSD. This addresses the missing path-conditioned coupling without adding a
  flexible multiplier or a new post-hoc observable.
- **PRL implication:** T023--T024 now supports a narrow, non-circular
  structure--return-memory association plus a held-out structural predictor of
  correlation shape. It does not support a quantitative MSD closure, unique
  causality, \(D_\infty\), or manuscript-level mechanism claim. The failed
  simple closure is scientifically informative rather than a refutation of the
  broader mechanism.

## 2026-09-04 — T025 final event-rate-weighted accounting review: INCONCLUSIVE with technical qualification

- **Related task ID:** T025 / WENY-17.
- **Previous hypothesis:** The frequency of T023's walker-centred changed-mask
  event, weighted by its development-only conditional immediate return-budget
  release, could quantitatively account for the held-out dynamic-minus-frozen
  finite-horizon correlation budget and direct MSD without a fitted amplitude,
  intercept, lag shift, or revised event definition.
- **New evidence:** The raw packet, development-response, held-out structural
  prediction, and final response form an intact ancestry chain
  `622ec10` \(\rightarrow\) `bae3872` \(\rightarrow\) `5642665` \(\rightarrow\)
  `bda0637`. Their committed SHA-256 values agree with their provenance
  manifests, and \(\delta[m]\) and \(P[r]\) were locked before the final
  velocity allowlist of exactly 24 payloads was opened. The final artifact
  reports \(p=0.30\): \(\overline P=1.60149\), \(\Delta B=3.59164\),
  \(z_B=0.251\), \(\Delta M=15.06095\), \(z_M=24.086\); and \(p=0.45\):
  \(\overline P=1.37357\), \(\Delta B=28.30909\), \(z_B=5.202\),
  \(\Delta M=31.04207\), \(z_M=14.495\). Its frozen branch disposition is
  INCONCLUSIVE because dynamic direct/Green--Kubo reconstruction at \(p=0.45\)
  is \(z=2.897>2\).
- **Technical audit:** Provenance and staged access pass. The 2,000-draw seed
  `20260904` bootstrap does **not** implement the frozen uncertainty rule: it
  resamples held-out dynamic/static runs but not development IDs, and it keeps
  \(P[r]\) fixed rather than recomputing \(\delta[m]\) and \(P[r]\) per draw.
  Separately, finite-horizon direct MSD/return-budget values are averaged over
  \(T-H+1\) origins while the correlation estimator uses \(T-\ell\) origins;
  this deterministic estimator mismatch explains the \(p=0.45\)
  reconstruction statistic. It is a protocol issue, not a physical anomaly.
- **Interpretation:** The code-level INCONCLUSIVE status remains the only
  permissible frozen disposition: the failed reconstruction independently
  prevents PASS or FAIL under the stated rule. But the reported residual
  \(z\)-scores are not valid preregistered uncertainty estimates and cannot be
  used to claim that immediate event accounting succeeds or fails physically.
  T023's finite-horizon event--return-memory association remains valid and
  distinct from T025's unvalidated global accounting closure.
- **Decision:** Preserve all T025 artifacts unchanged, record the technical
  qualification, and make no post-hoc estimator repair, rerun, resampling,
  parameter addition, or model extension. Do not start a successor task or
  major manuscript consolidation.
- **New direction:** Human research-direction decision required. The question
  is whether to authorise a separately versioned technical-validation protocol
  before considering any new physical test; no physical follow-up is presently
  authorised.
- **PRL implication:** T025 cannot enter the manuscript as quantitative
  closure evidence or as a definitive negative mechanism result. The strongest
  justified result remains T023's local, finite-horizon association.

## 2026-09-07 — T025-C technical correction resolves the estimator and nested-bootstrap defects

- **Related task ID:** T025-C / WENY-17.
- **Previous hypothesis:** The original T025 technical qualification prevented
  the immediate event-rate-weighted predictor from being interpreted either as
  an adequate return-budget account or as a quantitative failure, because the
  bootstrap held \(P[r]\) fixed and the direct/MSD reconstruction used unequal
  finite-record weights.
- **New evidence:** The separately versioned correction is rooted directly at
  reviewed commit `71b68b9` and leaves the original T025 directory unchanged.
  Its source-hash audit reproduces all four frozen T025 hashes. It uses the
  prescribed three-population 2,000-draw resampling and exact matched-window
  displacement-square identity; all draws are valid and the maximum
  run-level identity residual is \(2.132\times10^{-14}\). Independent checks
  pass for 12 correction contracts and 17 original T025 contracts. At
  \(p=0.30\), \(\Delta B-P=2.12629\) with \(z=0.294\); at \(p=0.45\),
  \(\Delta B-P=26.51376\) with \(z=5.257\) and a positive residual in every
  retained draw. The corresponding direct-MSD residuals contain the separately
  measured instantaneous term and are not relabelled as event-only prediction.
- **Interpretation:** The implementation errors changed the technical status,
  not the original data, event label, matching, predictor, or physical model.
  The corrected packet analysis makes the \(p=0.45\) immediate-event deficit
  quantitatively robust, while \(p=0.30\) remains statistically compatible
  with the signed return budget. Therefore the immediate event-rate-weighted
  predictor is not a general accounting closure over both occupancies.
- **Decision:** Record T025-C as a technical PASS and a qualified reanalysis
  of already inspected data. Preserve the original T025 **INCONCLUSIVE**
  disposition and its blind artifacts unchanged; do not convert T025-C into a
  pristine held-out PASS or a global preregistered FAIL.
- **New direction:** A further physical hypothesis is needed only if the
  project continues to seek a general quantitative closure. The sole bounded
  candidate is that a walker-local renewal-event history over the return window
  controls the missing \(p=0.45\) signed return memory. This adds one physical
  degree of freedom—the time/history of prior changed-mask events—rather than
  a fit or a new global mode model. Human authorisation is required before any
  such task.
- **PRL implication:** T023's local finite-horizon association remains
  supported. T025-C provides a technically valid, qualified constraint that
  immediate event accounting is inadequate at \(p=0.45\), but it does not
  establish causal uniqueness, a universal closure, or \(D_\infty\).

## 2026-09-07 — Human decision fixes the bounded core-research scope

- **Related task ID:** Program scope / WENY-17.
- **Previous planning risk:** Older roadmap language could be read as requiring
  simultaneous all-occupancy, all-time, renewal-rate, system-size, and model-
  variant success before a defensible mechanism result could be retained.
- **Decision:** New production research is restricted to
  \(0.30\leq p\leq0.50\); do not add a study above \(p=0.50\) or conduct an
  exhaustive scan. Preserve references outside this interval. \(p=0.50\) is
  a possible future critical endpoint, not part of the completed T025-C
  correction. In finite periodic critical work, distinguish non-wrapping,
  wrapping, and full ensembles rather than applying a finite-cluster plateau
  formula indiscriminately.
- **Interpretation:** The objective remains the independently predictive chain
  renewal \(\to\) transport-relevant structural memory \(\to\) signed return
  correlations \(\to\) dynamic MSD in a physically justified domain. A
  domain-limited theory is admissible when its assumptions and failure boundary
  are explicit; it cannot be selected by post-hoc success alone. A future
  confirmation must use data independent of the packet that selected a method
  or domain. \(Q_{\rm tr}\) remains a candidate descriptor, not a target to be
  defended with added fitted parameters.
- **Conditional future objectives:** Broad parameter coverage, all-time
  validity, universal scaling, microscopic-rule variants, and a \(p=0.50\)
  endpoint are conditional strengthening or future objectives. They are not
  simultaneous prerequisites for retaining a narrower validated result, and
  this entry does not alter any historical task criterion or outcome.
- **Next decision:** The completed T025-C reanalysis leaves one candidate,
  not an automatically launched task: independently test whether
  walker-local renewal-event history predicts the robust \(p=0.45\) signed
  return residual in a preregistered new packet within the fixed scope.

## 2026-09-07 — One bounded next-study proposal prepared; no study launched

- **Related task ID:** Next-study proposal / WENY-17.
- **Question:** Can a single preceding-window changed-mask history bit predict
  the corrected \(p=0.45\) signed return-budget residual beyond the immediate
  event predictor, rather than merely reweighting event strata?
- **Proposal:** `BOUNDED_NEXT_STUDY_PROPOSAL.md` defines a new 18-record,
  \(p=0.45\)-only, preregistered packet with development, confirmation, and
  static partitions; no existing T025-C run may supply confirmation. The
  primary target is \(\Delta B\), not the full MSD or \(D_\infty\); the
  immediate predictor and a within-stratum time-shuffled-history control are
  retained comparators.
- **Status:** This is exploratory selection based on inspected T025-C evidence,
  not a physical conclusion. The proposal specifies a quantitative success
  rule and stopping rule but does not authorise simulation, a new model, or a
  successor task. Human approval is required before implementation.
## 2026-09-07 — History-conditioned aggregate estimator withdrawn; pair-interaction candidate retained for approval

- **Related task ID:** WENY-17 / proposed successor to T025-C.
- **Previous hypothesis:** A one-bit preceding changed-mask-event history,
  added to the immediate-event predictor, could systematically account for the
  robust \(p=0.45\) signed return-budget residual.
- **New evidence:** The completed analytical check at
  `6b37c61eef3c12877a185d00d8717e2c1d7fc219` derives
  \(P_{\rm hist}-P_{\rm imm}=\sum_m\pi_m^C(q_m^C-q_m^D)(\delta_{m1}-\delta_{m0})\).
  Development and confirmation are specified at the same physical parameters,
  so the two history mixtures agree in population. The synthetic example
  changes them deliberately and establishes only mathematical non-equivalence
  under a mixture shift. The specified within-run, pre-mask-stratum
  history-label shuffle preserves the weights in the stated aggregate predictor
  and cannot be a temporally discriminating control.
- **Interpretation:** The added bit can describe a conditional response, but
  the proposed aggregate improvement is a sampled-mixture/re-averaging effect,
  not evidence for a systematic missing accounting contribution. This does not
  rule out physical event history; it rules out this estimator as the proposed
  physical test.
- **Decision:** **REVISE / WITHDRAW THE CURRENT CONSTRUCTION.** Preserve the
  completed derivation and T025-C result; do not reopen T025-C or repair the
  withdrawn construction by adding history groups, weights, or fitted terms.
- **Single replacement candidate:** If approved, use one disjoint 18-record
  \(p=0.45\), \(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\), \(H=256\)
  packet to measure the exact matched four-cell interaction of two same-walker
  changed-mask events with overlapping return windows. The confirmation
  predictor adds independently measured ordered-pair exposure times this
  development-only interaction with unit coefficient. A timestamp-permuted
  pair-exposure control, rather than an invariant label shuffle, tests temporal
  specificity. This is a direct test of non-additive missing accounting, not a
  larger set of history bins.
- **Status and decision gate:** No production task is authorised. The sole
  pending scientific decision is whether the human researcher approves this
  bounded pair-interaction study. PASS would establish only a finite-horizon
  \(p=0.45\) accounting contribution; FAIL/INCONCLUSIVE would stop automatic
  expansion and return to a human direction decision.

## 2026-09-07 — T026 ordered-event interaction confirmation: INCONCLUSIVE

- **Related task ID:** T026 / WENY-17.
- **Question:** Can the robust \(p=0.45\) immediate signed-return residual be
  materially and temporally specifically reduced by the four-cell interaction
  of two same-walker changed-mask events with overlapping return windows?
- **New evidence:** The single authorised 18-record packet used the locked
  \(p=0.45\), \(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\), and
  \(H=256\) conditions. Independent review verified all 12 pre-production and
  staging contracts, the 3,461,266-byte raw archive SHA-256
  `0f029e1705fc72b1acd186b3fa0ca96eed3285083a68873fce72f212f086862d`, and
  all 66 manifest payload hashes. The result-only bootstrap correction was
  independently reproduced byte-for-byte; it propagates development,
  confirmation, and static run uncertainty while preserving raw and velocity
  artifacts.
- **Result:** The immediate residual is \(17.2233\) with \(z=6.056\). The
  pair-corrected residual is \(16.7761\) with \(z=4.791\), and its 95%
  explained-residual interval is \([-0.1639,0.2803]\). The timestamp-permuted
  pair-exposure control is non-discriminating. Matched-window reconstruction
  identities are exact.
- **Decision:** Execution/accounting is PASS WITH MINOR CORRECTION; the
  preregistered scientific outcome is **INCONCLUSIVE**. This excludes neither
  T023's bounded finite-horizon structure--return-memory association nor the
  broader hypothesis. It limits only this pair-truncated accounting candidate.
- **PRL implication and gate:** The independent quantitative
  structure--dynamics closure remains BLOCKING. Preserve all T026 artifacts;
  do not add a successor packet, fitted term, parameter, T025-C rerun, or data
  expansion, and do not start manuscript consolidation. Any new physical
  direction requires a genuine human decision.

## 2026-09-08 — T027 existing-data return-budget decomposition

- **Question:** Which term in the existing T026 records locates the gap between
  the immediate changed-event predictor and the dynamic-minus-frozen full
  return budget, without extending the event model?
- **Result:** The exhaustive E/U/R balance and 2,000-draw three-population
  bootstrap give \(\Delta S=19.0804\) [14.0370,24.2505] and the explicit
  anchored balance \(\Delta b=19.2775\) [14.1253,24.7315] =
  \(T+U_{\rm background}+R+\epsilon_b\), with numerical
  \(\epsilon_b=0\). All 16 masks are supported, so the separate support
  convention difference is zero. \(P_{\rm imm}=1.7625\)
  [0.9550,2.5566], \(T-P_{\rm imm}=0.8835\) [-0.4677,2.1991],
  \(U_{\rm background}=16.6314\) [11.7039,21.7615], \(R=0\), and
  \(K=-0.1971\) [-1.2671,0.8656]. The locked pair increment leaves
  \(\Delta S-P_{\rm pair}=16.8526\) [11.6050,22.2076].
- **Interpretation:** Locally unchanged events in a renewing network carry the
  dominant omitted accounting background. This is a bookkeeping location, not
  a frozen counterfactual, causal mechanism, or evidence for a higher-order
  event model.
- **Decision:** Preserve the T026 scientific INCONCLUSIVE classification. Do
  not extend the event model or collect data. A smallest future discriminating
  test would require an independently controlled frozen-like local-transition
  counterfactual; whether to design such a study is a human decision.

## 2026-09-08 — T028 matched-state continuation/freezing pilot

- **Question:** Holding a rank-selected attempted-but-locally-unchanged
  post-step state fixed, does future renewal materially change the direct
  finite-window return budget relative to a frozen future, and how does that
  compare with the existing T026 static-reference ensemble?
- **Protocol and provenance:** Human authorisation capped the run at six parent
  seeds, 16 pre-masks, and 96 checkpoints. The committed V1 selection lock was
  preserved. Before accepting any branch result, the checkpoint was technically
  revised to retain every walker position, rather than only the tagged walker;
  V2 leaves seeds, origins, weights, bootstrap seed, and effect criterion
  unchanged. This is required because the simulator uses one unified RNG
  stream. All 96 V2 checkpoints replayed exactly before their A/B forks.
- **Result:** The preregistered primary A--B anchored \(b(H)\) estimate is
  \(-40.1589\) with 95% interval \([-320.1378,241.5858]\), hence UNRESOLVED
  under the locked exploratory rule. The exact finite-window identity
  \(A-C=(A-B)+(B-C)\) holds to floating-point precision. The descriptive
  full-window \(S(H)\) decomposition is A--B \(=38.5256\)
  \([29.8098,47.3835]\), B--C \(=-14.6820\)
  \([-21.4405,-7.9331]\), and A--C \(=23.8436\)
  \([17.9726,29.6772]\).
- **Decision:** Preserve this as a finite-horizon, conditional bookkeeping
  pilot. It establishes neither a unique physical mechanism nor a quantitative
  structure--dynamics closure, and does not support \(D_\infty\) or manuscript
  consolidation. Do not launch a successor, alter the event model, fit a term,
  expand the data, or vary parameters without a new human decision.

## 2026-09-08 — Existing-data synthesis fixes one first prediction target

- **Related task ID:** T029 / WENY-17.
- **Decision:** Accept T027 as limited accounting and accept the T028 V2
  technical/reproducibility correction while retaining its anchored-\(b\)
  primary outcome as **UNRESOLVED**. Do not reinterpret the resolved
  conditional \(S(H)\) contrast as a causal closure.
- **Evidence anchor:** The actual manuscript `p=.380`, `M=200`, `gamma=1`
  curve is the immutable `data/dynamic_pilot/` aggregate single-origin record.
  At `tau_bond=10^5`, its stored alpha minimum is `.1148122` at `t=1533` and
  first recovery through .8 is `t=92137`.
- **First target:** A future initial-time MSD test is restricted to
  `10^3<=t<=10^5` at that one point, with a matched quasi-static initial-time
  reference and no calibration to dynamic MSD, derived alpha, a fitted tail,
  or \(D_\infty\). The historical files cannot supply a correlation calculation
  or held-out split.
- **Gate:** No study starts from this entry. The sole recommendation is one
  preregistered matched-protocol recorder study with independent run IDs and a
  locked development/confirmation split; it distinguishes the slow crossover
  from the unrelated short, conditional `p=.45` diagnostics.
