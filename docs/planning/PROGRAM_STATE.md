# Dynamic Percolation Paper II — Program State

Last updated: 2026-09-01

## Validated foundations

- **T001 — static finite-cluster spectral / Green--Kubo theory:** independently validated.
- **D000 — historical dynamic data:** audited; it is historical context rather than a new dynamic-transport result.
- **D001 — dynamic PBC simulator instrumentation:** technically validated and integrated at source commit `333e934e541a2237f3b588855e7ddd908a13c42e`. The immutable repository-local legacy reference has SHA256 `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`; the six-test regression validates source provenance, recorder invariance, binary trajectory reading, seed behavior, and exact static control.
- **T002 — stationary Green--Kubo/MSD pilot:** independently passed as a **finite-time reconstruction control only**. Across eight independent run IDs per condition, the per-run Fejer reconstruction \(D_F(256)\) agrees with its matching \(\mathrm{MSD}_{\rm direct}(256)/(4\cdot256)\) endpoint: paired \(z=0.710\) for the frozen-network control, \(0.350\) for \(\tau_{\rm bond}=100\), and \(0.592\) for \(\tau_{\rm bond}=10\). The raw cutoff and 128--256 MSD slope are diagnostics, not common finite-time transport estimates.

D001 is a **pipeline validation only**. It does not establish a stationary velocity correlation, an MSD/Green--Kubo relation, a diffusion coefficient, an escape mechanism, or a structural-memory model.

T002 establishes the finite-horizon Green--Kubo/MSD reconstruction convention and the recorded static/dynamic return-correlation control. It does **not** establish \(D_\infty\), a nonzero static diffusion constant, asymptotic dynamic diffusion, an escape mechanism, or a structural-memory model.

## Current scientific gate

**Gate 2 — structural/return-memory pilot:** independently reviewed on
`agent/physics-research-codex/29017cb9eaee` (commit `8387bb6`).  The frozen
protocol used a walker-independent, fixed-probe transition-kernel overlap with
an all-distinct-run structural null, and a separately measured parity-resolved
walker velocity-return statistic.  Across eight independent run IDs at each
of \(\tau_{\rm bond}=10,50,100\), the preregistered ordering gate passed:
\(t_{\rm struct}=(9,42,82)\), \(t_{\rm ret,even}=(8,24,38)\), and
\(t_{\rm ret,odd}=(5,11,15)\); all 2,000 run-ID bootstrap resamples retained
the three strict orderings.  The committed raw-data manifest was independently
matched to all 24 locally retained raw records.

This is a validated, non-circular **correlation-level** result: the structural
observable contains no walker trajectory and the return statistic is separately
computed.  It does not yet distinguish structural control of return memory
from the common externally imposed renewal clock, because all three quantities
were varied only by \(\tau_{\rm bond}\).  It therefore does not establish a
general structural-memory mechanism, escape, topology-change control, or
asymptotic diffusion.

**Gate 3 — fixed-clock density control:** independently reviewed on
`agent/physics-research-codex/8d586b1e25df` (commit `f12c70a`).  With
\(\tau_{\rm bond}=50\), \(M=100\), and the frozen T003 probe/null, the
pre-registered three-density criterion was not supported.  At
\(p=(0.32,0.38,0.44)\), the observed times are
\(t_{\rm struct}=(42,42,40)\), \(t_{\rm ret,even}=(28,24,20)\), and
\(t_{\rm ret,odd}=(17,11,9)\).  The structural rank is undefined because
of the \(p=0.32/0.38\) tie, while the two return ranks agree; the frozen
joint matching-rank support is \(0.102\), below the pre-registered \(0.80\)
threshold.  All 24 raw records, including the retained T003 reference, and
all three reductions were independently byte-verified.

The selected fixed-probe structural memory time is therefore **NOT SUPPORTED**
as a robust fixed-clock predictor of the parity-resolved return-memory times.
T003 remains a valid renewal-sequence correlation, but it cannot be promoted
to a quantitative structural-control mechanism.  This negative control does
not invalidate T001, D001, or T002, and it does not prove that every possible
structural observable is irrelevant.

## Human decision gate — PRL research direction

No validated central mechanism remains that is both discriminating and
PRL-level: the surviving T003 result is an expected shared-clock correlation,
and T004 rejects its fixed-clock extension.  Do not launch additional density
or system-size scans, or replace the observable post hoc, to repair this
outcome.  A credible route back to PRL requires a new, independently motivated
and pre-registered causal/mechanistic intervention rather than an incremental
robustness test.  The researcher must decide whether to authorize that
substantive pivot or to stop the present PRL-mechanism program; no manuscript
integration is currently justified.

## T002 production-data provenance requirement

Every T002 production trajectory must be compiled with `D001_SOURCE_CODE_ID` set to an immutable identifier for the exact simulator source (the integrated Git commit or a full cryptographic source hash). The resulting metadata must not retain the fallback value `unversioned-build`. Record the compile command, source identifier, configuration, run ID, and trajectory SHA256 with each production dataset. Run IDs, not walkers sharing one lattice/RNG history, are the independent replicates for uncertainty estimation.
