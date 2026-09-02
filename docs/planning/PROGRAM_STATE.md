# Dynamic Percolation Paper II — Program State

Last updated: 2026-09-02

## Validated foundations

- **T001 — static finite-cluster spectral / Green--Kubo theory:** independently validated.
- **D000 — historical dynamic data:** audited; it is historical context rather than a new dynamic-transport result.
- **D001 — dynamic PBC simulator instrumentation:** technically validated and integrated at source commit `333e934e541a2237f3b588855e7ddd908a13c42e`. The immutable repository-local legacy reference has SHA256 `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`; the six-test regression validates source provenance, recorder invariance, binary trajectory reading, seed behavior, and exact static control.
- **T002 — stationary Green--Kubo/MSD pilot:** independently passed as a **finite-time reconstruction control only**. Across eight independent run IDs per condition, the per-run Fejer reconstruction \(D_F(256)\) agrees with its matching \(\mathrm{MSD}_{\rm direct}(256)/(4\cdot256)\) endpoint: paired \(z=0.710\) for the frozen-network control, \(0.350\) for \(\tau_{\rm bond}=100\), and \(0.592\) for \(\tau_{\rm bond}=10\). The raw cutoff and 128--256 MSD slope are diagnostics, not common finite-time transport estimates.

D001 is a **pipeline validation only**. It does not establish a stationary velocity correlation, an MSD/Green--Kubo relation, a diffusion coefficient, an escape mechanism, or a structural-memory model.

T002 establishes the finite-horizon Green--Kubo/MSD reconstruction convention and the recorded static/dynamic return-correlation control. It does **not** establish \(D_\infty\), a nonzero static diffusion constant, asymptotic dynamic diffusion, an escape mechanism, or a structural-memory model.

- **T003 — structural-memory discrimination pilot:** completed on
  `agent/physics-research-codex/29017cb9eaee` at
  `8387bb698b93d75774d8c62d4e5ac8f6b4bf3b7c`, and awaiting independent
  scientific review.  The preregistered finite-horizon criterion is met at
  \(M=100\), \(p=0.38\), and \(\tau_{\rm bond}=(10,50,100)\):
  \(t_{\rm struct}=(9,42,82)\), \(t_{\rm ret,even}=(8,24,38)\), and
  \(t_{\rm ret,odd}=(5,11,15)\).  All three strict orderings persist in
  1.000 of retained run-ID bootstrap resamples (pre-registered threshold
  0.800).  The structural observable is a fixed-probe, degree-normalized
  transition-kernel overlap with an all-distinct-run renewal-matched null;
  it is computed without walker positions or trajectories.  The raw-data
  provenance manifest records SHA256 hashes for all 24 runs, and the
  definition-level test suite passes 6/6 tests.

## Current scientific gate

**Gate 2 — independent structural-memory discrimination** has passed its
pre-registered *narrow* ordering criterion and is now at independent-review
handoff.  The implementation evidence reports a reproducible finite-horizon
ordering relation between an independently measured fixed-probe structural
memory time and parity-resolved walker return-memory times in the selected
three-condition renewal series.  It does not, by itself, establish a general
mechanism, causal control, escape, topology change, or asymptotic transport:
all three measured times co-vary with the imposed renewal time, and no
fixed-\(\tau_{\rm bond}\) structural control has yet been tested.

The independent reviewer must judge scientific correctness, PRL-level
significance, evidentiary sufficiency, and robustness sufficiency separately.
The smallest implementation-ready discriminating follow-up is a preregistered
fixed-\(\tau_{\rm bond}=50\) density-control test at two added densities (for
example \(p=0.32\) and \(p=0.44\)), retaining the same fixed-probe observable,
parity-resolved return statistic, eight independent run IDs, and bootstrap
analysis.  It would test whether the structural/return relation survives after
the obvious common renewal-clock explanation is held fixed.  This is a
candidate decisive test for reviewer approval, not an approved mechanism
claim or an exhaustive validation program.

The frozen-network and dynamic controls remain controls rather than exact
numerical identities or asymptotic transport results.  T001, D001, and T002
remain validated foundations; do not reopen them absent genuinely
contradictory evidence.

## T002 production-data provenance requirement

Every T002 production trajectory must be compiled with `D001_SOURCE_CODE_ID` set to an immutable identifier for the exact simulator source (the integrated Git commit or a full cryptographic source hash). The resulting metadata must not retain the fallback value `unversioned-build`. Record the compile command, source identifier, configuration, run ID, and trajectory SHA256 with each production dataset. Run IDs, not walkers sharing one lattice/RNG history, are the independent replicates for uncertainty estimation.
