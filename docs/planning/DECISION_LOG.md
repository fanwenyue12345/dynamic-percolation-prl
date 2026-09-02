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

## 2026-09-02 — T003 narrow ordering gate independently validated; mechanism claim remains open

- **Related task ID:** T003 / Gate 2
- **Previous hypothesis:** Independently measured local structural memory might quantitatively control parity-resolved walker return memory as renewal is slowed.
- **New evidence:** The preregistered branch `agent/physics-research-codex/29017cb9eaee` was independently audited at `8387bb6`.  Its fixed probes contain no walker positions or trajectories; its return statistic is separately formed from walker velocities; and its all-distinct-run structural null is recomputed inside the run-ID bootstrap.  The 24 local raw records match every committed SHA256 manifest entry.  The frozen three-condition analysis gives \(t_{\rm struct}=(9,42,82)\), \(t_{\rm ret,even}=(8,24,38)\), and \(t_{\rm ret,odd}=(5,11,15)\) at \(\tau_{\rm bond}=(10,50,100)\); all three strict orders persist in 2,000/2,000 run-ID bootstrap resamples.
- **Interpretation:** T003 establishes a reproducible, non-circular measurement-level association between a local transition-kernel memory time and parity-resolved return-memory times over the tested renewal sequence.  It is not yet a quantitative structural-control relation: all three times were varied through the same externally set renewal clock, so that clock remains a plausible common cause.
- **Decision:** Accept the preregistered narrow ordering result.  Do not promote it to a structural-memory mechanism, escape/topology-change statement, or asymptotic-transport result.  T001, D001, and T002 remain validated foundations and are not reopened.
- **New direction:** Run the smallest discriminating control at fixed \(\tau_{\rm bond}=50\): add pre-registered \(p=0.32\) and \(p=0.44\) conditions, with eight independent run IDs each and the same frozen structural observable/null, parity-resolved return analysis, and run-ID bootstrap as the \(p=0.38\) reference.  Pre-register the association criterion before generation; the result must decide whether the relation survives after the shared renewal clock is held fixed.
- **PRL implication:** The present result strengthens the eventual story but does not yet satisfy the PRL requirement for a quantitative, discriminating structural/dynamical-memory connection.  The fixed-clock density control is a blocking, bounded correction for a mechanism-level manuscript claim; if it fails, the manuscript must use only correlation-level wording and reassess PRL significance.

## 2026-09-02 — T004 fixed-clock control does not support the structural-control hypothesis

- **Related task ID:** T004 / Gate 3
- **Previous hypothesis:** The fixed-probe structural-memory time would remain rank-associated with both parity-resolved return-memory times when density changes at fixed \(\tau_{\rm bond}=50\), thereby distinguishing the T003 relation from a common renewal-clock effect.
- **New evidence:** The pre-registered control at `agent/physics-research-codex/8d586b1e25df` was independently audited at `f12c70a`.  All 24 raw records (72 SHA256 entries) match their manifest; the retained \(p=0.38\) reference exactly matches T003 provenance; a fresh \(p=0.32\), run-1 raw replay and all three C++ reductions are byte-identical.  The frozen analysis reproduces \(t_{\rm struct}=(42,42,40)\), \(t_{\rm ret,even}=(28,24,20)\), and \(t_{\rm ret,odd}=(17,11,9)\) at \(p=(0.32,0.38,0.44)\), with a joint strict-rank bootstrap support of \(0.102\), below the \(0.80\) acceptance threshold.
- **Interpretation:** The two return-memory envelopes retain a density ordering, whereas the selected structural time does not form a matching strict order.  The proposed fixed-clock structural/return association is not supported.  This is a failed strong hypothesis, not an implementation, estimator, or provenance failure.
- **Decision:** Retain and report the non-supporting outcome.  Reclassify the selected structural-memory-control mechanism as **NOT SUPPORTED**.  Preserve T003 only as a scoped shared-renewal correlation and do not use mechanism, causal, escape, topology-change, or asymptotic-diffusion wording.
- **New direction:** Do not repair the result through post-hoc observable replacement or incremental parameter scans.  A new PRL case would require a separately motivated, pre-registered causal/mechanistic intervention; its scientific value and cost constitute a human research-direction choice.
- **PRL implication:** The surviving correlation-level result is not presently a sufficiently novel or discriminating PRL central claim.  Manuscript consolidation is not authorized.  This is a HUMAN DECISION GATE: authorize a substantive new mechanism program or stop the current PRL-mechanism route.
