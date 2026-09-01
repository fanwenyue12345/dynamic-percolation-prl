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
