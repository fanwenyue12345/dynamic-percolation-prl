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

## 2026-09-02 — T008 independently reviewed terminal FAIL; close the effective-renewal causal-mechanism route

- **Related task ID:** T008 / WENY-17
- **Previous hypothesis:** A selected bond renewal incident on the target walker's current site would have a sign-definite finite-horizon causal endpoint effect: a local gain would increase, and a local loss would decrease, the paired target squared unwrapped displacement relative to an exact selected-bond no-op.
- **New evidence:** Commit `dbfbdd798fcb984a593cbf20a8474027b77e7422` preserved 96 paired raw records across 16 run IDs, gain/loss/neutral labels, and \(\tau_{\rm bond}=100,200\). Independent review reran 8/8 tests, regenerated the deterministic analysis, verified every raw record, and recomputed all 96 stored SHA-256 values. The local incident definition, selected-bond-only no-op, matched future-RNG schedule, run-ID bootstrap, and frozen two-\(\tau\) rule were intact. The neutral control was exactly null, while gain and loss mean effects had the opposite signs to the preregistered directions at both \(\tau\) values.
- **Interpretation:** In this exact production regime and at `H=64`, the proposed sign-definite local causal endpoint response is not supported; the outcome is more decisive than an underpowered positive result. This does not establish any local causal transport enhancement/suppression, the effective-renewal causal mechanism, or an \(\alpha(t)\)-valley explanation. It is not a claim about untested parameters, horizons, or observables.
- **Decision:** Record T008 as a technically valid, preregistered negative result with scientific outcome **FAIL**. The preregistered terminal criterion is met.
- **New direction:** Close the effective-renewal causal-mechanism route. Do not launch a substitute causal experiment, broad parameter scan, horizon or endpoint modification, or replacement observable under this route.
- **PRL implication:** No manuscript mechanism integration is authorized from T008. The result narrows the program by excluding this bounded causal mechanism route; it does not support a broader negative transport claim.
