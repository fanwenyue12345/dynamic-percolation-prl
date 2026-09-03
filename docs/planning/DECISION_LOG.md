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

## 2026-09-03 — Canonical route repaired: return-memory transfer is primary

- **Related task ID:** Program-state repair; next task reserved as
  **T017 — Dynamic Return-Memory Transfer and \(Q_{\rm tr}\) Identification**
  (**BLOCKED** pending an independent audit of existing trajectory and
  observable support for the first negative-tail calculation).
- **Previous hypothesis:** The program had drifted toward an alpha-valley or
  cluster-escape-first account of dynamic transport.
- **New evidence:** T001 establishes the exact finite-cluster spectral /
  Green--Kubo foundation: negative return correlations cancel the positive
  instantaneous contribution responsible for static localization. T002
  independently validates the finite-time stationary Green--Kubo/MSD
  reconstruction framework. T010 independently passes a bounded,
  censoring-aware real-space episode closure at the two sealed conditions only
  when walker-local inter-episode correlations are retained. T013 is a valid
  negative result for its preregistered block-slope alpha diagnostic, and T014
  fails the exact original-manuscript alpha estimator's frozen simultaneous
  criterion at both permitted tau values. T015 supplies bounded descriptive
  size-conditioned escape/exploration evidence; T016 falsifies its three
  pre-sealed, zero-parameter finite-horizon escape-clock candidates. None of
  these results establishes the missing microscopic return-memory transfer.
- **Interpretation:** Escape and alpha diagnostics preserve useful bounded
  information, but neither supplies the primary explanatory bridge. The
  nontrivial question is how renewal interrupts or weakens the frozen negative
  return-correlation cancellation, thereby changing the Green--Kubo sum.
- **Decision:** Make the Green--Kubo / return-memory route authoritative.
  Preserve all task history without relabeling past task identifiers;
  specifically, historical T015 remains the cluster-resolved
  escape/exploration packet and is not repurposed as the correlation-transfer
  study.
- **New direction:** Before any new physics calculation, audit whether existing
  T002, T010, and T011 records support a first run-ID-resolved comparison of
  \(C_{\rm fr}(k)\), \(C_{\rm dyn}(k;\tau_{\rm bond})\), their difference,
  and the cumulative Green--Kubo sum. If they do, start the smallest T017
  negative-tail study; only then identify the simplest stable \(Q_{\rm tr}\)
  and test whether it predicts transport information held out from its
  definition.
- **PRL implication:** The prospective central claim is narrowly framed:
  renewal selectively weakens frozen negative return-memory cancellation and
  thus restores transport. A manuscript may not claim a universal transfer
  object, a predictive \(C_{\rm fr}\to C_{\rm dyn}\) map, an asymptotic
  transport coefficient, or equivalence to the escape coarse-graining until
  those statements are independently demonstrated.
