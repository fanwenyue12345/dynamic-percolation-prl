# Dynamic Percolation Paper II — Program State

Last updated: 2026-09-03

## Validated foundations

- **T001 — static finite-cluster spectral / Green--Kubo theory:** independently validated.
- **D000 — historical dynamic data:** audited; it is historical context rather than a new dynamic-transport result.
- **D001 — dynamic PBC simulator instrumentation:** technically validated and integrated at source commit `333e934e541a2237f3b588855e7ddd908a13c42e`. The immutable repository-local legacy reference has SHA256 `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`; the six-test regression validates source provenance, recorder invariance, binary trajectory reading, seed behavior, and exact static control.
- **T002 — stationary Green--Kubo/MSD pilot:** independently passed as a **finite-time reconstruction control only**. Across eight independent run IDs per condition, the per-run Fejer reconstruction \(D_F(256)\) agrees with its matching \(\mathrm{MSD}_{\rm direct}(256)/(4\cdot256)\) endpoint: paired \(z=0.710\) for the frozen-network control, \(0.350\) for \(\tau_{\rm bond}=100\), and \(0.592\) for \(\tau_{\rm bond}=10\). The raw cutoff and 128--256 MSD slope are diagnostics, not common finite-time transport estimates.

D001 is a **pipeline validation only**. It does not establish a stationary velocity correlation, an MSD/Green--Kubo relation, a diffusion coefficient, an escape mechanism, or a structural-memory model.

T002 establishes the finite-horizon Green--Kubo/MSD reconstruction convention and the recorded static/dynamic return-correlation control. It does **not** establish \(D_\infty\), a nonzero static diffusion constant, asymptotic dynamic diffusion, an escape mechanism, or a structural-memory model.

## Current scientific gate

**Gate 2 — independent structural-memory discrimination** is the next scientific gate.

Before a Gate-2 claim can be evaluated, the task must pre-register:

- a structural observable;
- a renewal-matched null/control comparison;
- an analysis horizon;
- independent-run uncertainty treatment;
- an acceptance / rejection criterion.

The frozen-network and dynamic controls remain controls rather than asymptotic transport claims. No Jaccard, \(Q_{\mathrm{struct}}\), \(Q_{\mathrm{tr}}\), escape, or memory-filter prediction has yet been validated.

### T022 fixed-clock control — completed, INCONCLUSIVE

T022 tested the minimum fixed-clock control for the candidate local
transition-kernel-persistence bridge: at fixed \(M=100\), \(\gamma=1\), and
\(\tau_{\rm bond}=50\), it compared static and renewing networks at only
\(p=0.30,0.45\), with eight independent runs per condition. The immutable
32-record raw archive is committed and independently verified; a clean
reduction reproduces the committed results exactly. All four finite-horizon
Green--Kubo/MSD reconstruction checks pass (\(|z|\leq2\)), but the two
preregistered joint anti-ordering fractions are both \(0.6395\), between the
PASS threshold \(0.80\) and falsification threshold \(0.20\).

**Disposition:** T022 neither establishes nor falsifies the proposed
fixed-clock structural-memory \(\to\) transport-release relation. It does not
remove the common-clock ambiguity, and it supplies no basis for a
mechanism-level PRL claim, a flexible-kernel extension, or a post-hoc parameter
addition. The one authorized discrimination test is exhausted. The program is
at a human research-direction gate before any further scientific task.

### T023 walker-centred discrimination — preregistered after the human decision

The researcher has retained the PRL mechanism target and authorised one
physically distinct Gate-2 test. The Stage-A audit verified that T010, T022,
and D001 records lack the joint same-step data required to label a tagged
walker's local transition-kernel change; no existing trajectory may be replayed
to fabricate that label. T023 therefore requires only a passive recorder,
whose source-invariance gate is byte-identical legacy output against D001's
reference simulator.

The frozen primary event is a change of the tagged walker's pre-move 4-bit
local transition mask across an unchanged renewal step. Its matched control is
an attempted renewal with the same pre-event mask but no local mask change.
The primary response is the finite-horizon Green--Kubo-weighted future return
budget; the outer uncertainty unit is an independent run. T023 has not yet
produced a scientific result. Its preflight and production scope are fixed in
`experiments/T023_walker_centered_structural_renewal_return_memory/PREREGISTRATION.md`.

## 2026-09-03 research checkpoint — locked scientific direction

The project should no longer expand by adding new observables without a specific failed test that requires them. The current scientific hierarchy is:

\[
\boxed{
\text{static spectral / return-correlation reference}
\rightarrow
\text{dynamic return-correlation change}
\rightarrow
\text{independent structural-memory discrimination}
\rightarrow
\text{MSD and }D_\infty\text{ prediction}
\rightarrow
\text{escape cross-validation}
}
\]

### Core physical hypothesis — still unvalidated

The working mechanism is:

> Dynamic renewal does not restore diffusion by adding an independent linear transport channel from the initial time. Instead, renewal changes the return-correlation budget that produces localization on a frozen finite cluster. Long-time diffusion may emerge when the negative frozen return memory is no longer able to complete its cancellation of the instantaneous step variance.

This is a **hypothesis to test**, not a validated conclusion.

### Immediate scientific priorities

1. Measure and compare matched stationary return correlations
   \[
   C_{\mathrm{fr}}(\ell),\qquad C_{\mathrm{dyn}}(\ell),
   \]
   with independent-run uncertainty.
2. Quantify the correlation-budget change
   \[
   \Delta C_\ell=C_{\mathrm{dyn}}(\ell)-C_{\mathrm{fr}}(\ell),
   \]
   without inferring asymptotic \(D_\infty\) from T002 finite-time reconstruction alone.
3. Pre-register and test an **independent** structural-memory observable. `Q_Lag` is only a candidate proxy, not the assumed answer. Alternative candidates may include local transition-kernel persistence or low-frequency mode overlap if the pre-registered candidate fails.
4. Only if an independent \(Q_{\mathrm{tr}}\) is supported, test whether it predicts the dynamic correlation, the stationary MSD, and ultimately \(D_\infty\) without fitting an independent linear tail.
5. Treat escape statistics as an independent coarse-grained cross-check, not as a substitute for the Green--Kubo / return-memory test.

### Exact / validated versus hypothetical

**Validated / controlled:** T001 static finite-cluster spectral theory; D001 instrumentation; T002 finite-horizon Green--Kubo/MSD reconstruction convention.

**Not yet validated:** asymptotic \(D_\infty\); structural memory; Jaccard as transport memory; \(Q_{\mathrm{tr}}\); memory-filter factorization; escape mechanism; \(D_{\mathrm{esc}}\simeq D_\infty\); universal collapse; model-rule robustness.

### Stop rule

Do not introduce a new physical observable merely because it is interesting. Add a new observable only when a current pre-registered test fails or leaves a specific ambiguity that the new observable is designed to resolve.

## Agent synchronization protocol

Before any **new scientific task** is started, the agent must read, in this order:

1. `docs/planning/CURRENT_RESEARCH_GATE.md`
2. `docs/planning/PROGRAM_STATE.md`
3. `docs/planning/DECISION_LOG.md`
4. `docs/planning/PRL_dynamic_percolation_todolist.md`
5. `manuscript/supplementary/apssamp_theory_rechecked_detailed.tex` when theory details are relevant.

Before execution, the agent must report briefly:

1. what has already been validated;
2. what remains hypothetical;
3. what the current scientific gate is;
4. how the requested task advances that gate;
5. what result would count as failure of the current hypothesis.

A task already in progress must finish under its original scope and acceptance criteria. New planning documents must not retroactively change a running task's hypothesis, protocol, or PASS/FAIL standard.

After each major gate, update `PROGRAM_STATE.md` and append a dated entry to `DECISION_LOG.md` **before** beginning the next scientific gate.

## T002 production-data provenance requirement

Every T002 production trajectory must be compiled with `D001_SOURCE_CODE_ID` set to an immutable identifier for the exact simulator source (the integrated Git commit or a full cryptographic source hash). The resulting metadata must not retain the fallback value `unversioned-build`. Record the compile command, source identifier, configuration, run ID, and trajectory SHA256 with each production dataset. Run IDs, not walkers sharing one lattice/RNG history, are the independent replicates for uncertainty estimation.
