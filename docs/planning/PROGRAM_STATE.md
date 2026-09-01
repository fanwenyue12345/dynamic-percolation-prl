# Dynamic Percolation Paper II — Program State

Last updated: 2026-09-01

## Validated foundations

- **T001 — static finite-cluster spectral / Green--Kubo theory:** independently validated.
- **D000 — historical dynamic data:** audited; it is historical context rather than a new dynamic-transport result.
- **D001 — dynamic PBC simulator instrumentation:** technically validated and integrated at source commit `333e934e541a2237f3b588855e7ddd908a13c42e`. The immutable repository-local legacy reference has SHA256 `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`; the six-test regression validates source provenance, recorder invariance, binary trajectory reading, seed behavior, and exact static control.

D001 is a **pipeline validation only**. It does not establish a stationary velocity correlation, an MSD/Green--Kubo relation, a diffusion coefficient, an escape mechanism, or a structural-memory model.

## Current scientific gate

**T002 — Dynamic Green--Kubo and Return-Correlation Validation** must establish, with independent-run uncertainty:

1. stationary dynamic velocity correlation \(C(\ell)\);
2. direct stationary MSD and its Green--Kubo reconstruction;
3. agreement (or a resolved disagreement) between \(D_{\mathrm{GK}}\) and independently measured \(D_{\mathrm{MSD}}\);
4. static versus dynamic negative-return correlation structure, including the exact static control; and
5. a fast-renewal benchmark where technically achievable.

No Jaccard, \(Q_{\mathrm{struct}}\), \(Q_{\mathrm{tr}}\), escape, or memory-filter prediction should be interpreted before T002 passes.

## T002 production-data provenance requirement

Every T002 production trajectory must be compiled with `D001_SOURCE_CODE_ID` set to an immutable identifier for the exact simulator source (the integrated Git commit or a full cryptographic source hash). The resulting metadata must not retain the fallback value `unversioned-build`. Record the compile command, source identifier, configuration, run ID, and trajectory SHA256 with each production dataset. Run IDs, not walkers sharing one lattice/RNG history, are the independent replicates for uncertainty estimation.
