# Dynamic Percolation Paper II — Program State

Last updated: 2026-09-02

## Validated foundations

- **T001 — static finite-cluster spectral / Green--Kubo theory:** independently validated.
- **D000 — historical dynamic data:** audited; it is historical context rather than a new dynamic-transport result.
- **D001 — dynamic PBC simulator instrumentation:** technically validated and integrated at source commit `333e934e541a2237f3b588855e7ddd908a13c42e`. The immutable repository-local legacy reference has SHA256 `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`; the six-test regression validates source provenance, recorder invariance, binary trajectory reading, seed behavior, and exact static control.
- **T002 — stationary Green--Kubo/MSD pilot:** independently passed as a **finite-time reconstruction control only**. Across eight independent run IDs per condition, the per-run Fejer reconstruction \(D_F(256)\) agrees with its matching \(\mathrm{MSD}_{\rm direct}(256)/(4\cdot256)\) endpoint: paired \(z=0.710\) for the frozen-network control, \(0.350\) for \(\tau_{\rm bond}=100\), and \(0.592\) for \(\tau_{\rm bond}=10\). The raw cutoff and 128--256 MSD slope are diagnostics, not common finite-time transport estimates.

D001 is a **pipeline validation only**. It does not establish a stationary velocity correlation, an MSD/Green--Kubo relation, a diffusion coefficient, an escape mechanism, or a structural-memory model.

T002 establishes the finite-horizon Green--Kubo/MSD reconstruction convention and the recorded static/dynamic return-correlation control. It does **not** establish \(D_\infty\), a nonzero static diffusion constant, asymptotic dynamic diffusion, an escape mechanism, or a structural-memory model.

## Current scientific gate

**T008 — local incident-bond causal intervention: terminal FAIL; route closed.** The independently reviewed outcome at `dbfbdd798fcb984a593cbf20a8474027b77e7422` is technically valid and follows the frozen local event definition, selected-bond-only no-op, matched future-RNG schedule, run-ID bootstrap, and two-\(\tau\) decision rule. Its scientific result is a preregistered negative outcome.

Within the exact T008 production regime (`M=200`, `p=0.50`, `gamma=1`, \(\tau_{\rm bond}=100,200\), `H=64`), a local one-step-kernel gain/loss does **not** exhibit the preregistered sign-definite paired endpoint response. The local-neutral control is exactly null; gain and loss means have the opposite signs to the proposed directions at both \(\tau\) values. This is not merely an underpowered positive claim.

This result does **not** establish local causal transport enhancement or suppression, the effective-renewal causal mechanism, or an explanation of the \(\alpha(t)\) valley. It also does not generalize to untested parameters, horizons, or observables. The effective-renewal causal-mechanism route is closed without a substitute experiment: no replacement causal test, parameter scan, horizon change, endpoint change, or manuscript mechanism integration is authorized.

## T002 production-data provenance requirement

Every T002 production trajectory must be compiled with `D001_SOURCE_CODE_ID` set to an immutable identifier for the exact simulator source (the integrated Git commit or a full cryptographic source hash). The resulting metadata must not retain the fallback value `unversioned-build`. Record the compile command, source identifier, configuration, run ID, and trajectory SHA256 with each production dataset. Run IDs, not walkers sharing one lattice/RNG history, are the independent replicates for uncertainty estimation.
