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

## 2026-09-02 — T003 narrow structural-memory ordering criterion met; independent review required

- **Related task ID:** T003 / Gate 2
- **Previous hypothesis:** A fixed-probe local transition-kernel memory time,
  measured independently of walker trajectories, could order the loss of
  parity-resolved walker return memory as bond renewal is accelerated.
- **New evidence:** The frozen T003 protocol on
  `agent/physics-research-codex/29017cb9eaee` at
  `8387bb698b93d75774d8c62d4e5ac8f6b4bf3b7c` used 24 checksum-recorded runs
  (eight independent run IDs for each of \(\tau_{\rm bond}=10,50,100\)) at
  \(M=100\), \(p=0.38\).  Its all-distinct-run structural null is recomputed
  inside each run-ID bootstrap resample.  The observed times are
  \(t_{\rm struct}=(9,42,82)\), \(t_{\rm ret,even}=(8,24,38)\), and
  \(t_{\rm ret,odd}=(5,11,15)\); all strict orderings survive in 1.000 of
  retained bootstrap resamples against the preregistered 0.800 threshold.
- **Interpretation:** The implementation evidence supports a narrow,
  finite-horizon non-circular *measurement* relation: the structural quantity
  is sampled at fixed probes without walker information, while the return
  quantity is derived from walker velocities.  It is not yet a quantitative
  mechanism or causal-control result, because the present three-condition
  comparison varies the common imposed renewal clock and provides no test
  conditional on that clock.
- **Decision:** Preserve the T003 pass and do not reopen T001, D001, or T002
  without contradictory evidence.  Record T003 as awaiting independent PRL
  scientific review, rather than promoting its ordering criterion to a
  mechanism or submission-readiness conclusion.
- **New direction:** The implementation-ready minimal discriminator is a
  preregistered fixed-\(\tau_{\rm bond}=50\) density control with two added
  densities (e.g. \(p=0.32\) and \(p=0.44\)), the unchanged probe/null and
  parity analysis, eight independent run IDs per density, and the same
  bootstrap.  It tests the structural/return relation after the direct common
  renewal-time explanation is held fixed.  The independent reviewer must
  approve the criterion and determine whether this is blocking or
  strengthening before execution.
- **PRL implication:** A manuscript may presently claim only a
  preregistered, quantitatively robust ordering relation within the selected
  renewal series.  It may not claim that structural memory controls, causes,
  or generally predicts dynamical memory, nor use this result for escape,
  topology-change, or asymptotic-diffusion language.
