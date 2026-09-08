# Dynamic Percolation Paper II — Program State

Last updated: 2026-09-07

## Validated foundations

- **T001 — static finite-cluster spectral / Green--Kubo theory:** independently validated.
- **D000 — historical dynamic data:** audited; it is historical context rather than a new dynamic-transport result.
- **D001 — dynamic PBC simulator instrumentation:** technically validated and integrated at source commit `333e934e541a2237f3b588855e7ddd908a13c42e`. The immutable repository-local legacy reference has SHA256 `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`; the six-test regression validates source provenance, recorder invariance, binary trajectory reading, seed behavior, and exact static control.
- **T002 — stationary Green--Kubo/MSD pilot:** independently passed as a **finite-time reconstruction control only**. Across eight independent run IDs per condition, the per-run Fejer reconstruction \(D_F(256)\) agrees with its matching \(\mathrm{MSD}_{\rm direct}(256)/(4\cdot256)\) endpoint: paired \(z=0.710\) for the frozen-network control, \(0.350\) for \(\tau_{\rm bond}=100\), and \(0.592\) for \(\tau_{\rm bond}=10\). The raw cutoff and 128--256 MSD slope are diagnostics, not common finite-time transport estimates.

D001 is a **pipeline validation only**. It does not establish a stationary velocity correlation, an MSD/Green--Kubo relation, a diffusion coefficient, an escape mechanism, or a structural-memory model.

T002 establishes the finite-horizon Green--Kubo/MSD reconstruction convention and the recorded static/dynamic return-correlation control. It does **not** establish \(D_\infty\), a nonzero static diffusion constant, asymptotic dynamic diffusion, an escape mechanism, or a structural-memory model.

## Current scientific gate

**Gate 2 — independent structural-memory discrimination** is partially passed
at the event-association level, but neither the fixed-origin multiplicative
closure nor the immediate event-rate-weighted accounting closure has supplied
a valid full transport account. No successor task is authorised without a
human research-direction decision.

Before a Gate-2 claim can be evaluated, the task must pre-register:

- a structural observable;
- a renewal-matched null/control comparison;
- an analysis horizon;
- independent-run uncertainty treatment;
- an acceptance / rejection criterion.

The frozen-network and dynamic controls remain controls rather than asymptotic
transport claims. No Jaccard, escape, asymptotic diffusion coefficient, or
general memory-filter prediction has been validated. T024 gives a bounded
held-out correlation-prediction result for its walker-centred \(Q_{\rm tr}\),
not a validated finite-horizon MSD closure.

### Human-fixed current scope — 2026-09-07

New production research is bounded to \(0.30\leq p\leq0.50\). This preserves
all existing reference results outside the interval but forbids new production
above \(p=0.50\) and exhaustive scans at this stage. \(p=0.50\) may later be
used as a critical-endpoint test, but is not part of T025-C. Necessary
analytical benchmarks and unit tests are outside this production restriction.

The target is a correct, independent prediction in an explicitly justified
physical domain—not a universal formula at every occupancy, renewal rate, and
time scale. A domain selected after inspection must be confirmed on independent
data, and a failure outside a stated domain does not invalidate a result inside
it. Conversely, a result cannot be retrospectively restricted to successful
points without a physical justification. Near criticality in finite periodic
systems, non-wrapping clusters, wrapping clusters, and the full ensemble must
remain distinct. The core chain remains renewal \(\to\) structural-memory
change \(\to\) signed return-correlation change \(\to\) dynamic MSD; no fitted
amplitude, intercept, or added model is authorised to rescue \(Q_{\rm tr}\) or
the immediate-event closure.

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

### T023 walker-centred discrimination — PASS, with a bounded claim

The researcher has retained the PRL mechanism target and authorised one
physically distinct Gate-2 test. The Stage-A audit verified that T010, T022,
and D001 records lack the joint same-step data required to label a tagged
walker's local transition-kernel change; no existing trajectory may be replayed
to fabricate that label. T023 therefore requires only a passive recorder,
whose source-invariance gate is byte-identical legacy output against D001's
reference simulator.

The frozen primary event was a change of the tagged walker's pre-move 4-bit
local transition mask across an unchanged renewal step. Its matched control was
an attempted renewal with the same pre-event mask but no local mask change.
The primary response was the finite-horizon Green--Kubo-weighted future return
budget; the outer uncertainty unit was an independent run.

T023 passed its frozen Gate-2 rule at \(M=100\), \(\gamma=1\),
\(\tau_{\rm bond}=50\), \(H=256\), and \(p=0.30,0.45\). Independent review
verified the 16-record immutable archive
`experiments/T023_walker_centered_structural_renewal_return_memory/data/t023_production_raw.tar.gz`
(SHA-256 `bf4cced381610afadcf181db0a0dae1db188698ec14f940a99f7c93475d2a83d`),
the eight eligible run IDs at each occupancy, both finite-horizon
direct/Green--Kubo reconstruction checks, and the preregistered joint-positive
fraction \(f_+=1.0000\). Thus, within this packet, a locally changed pre-move
transition mask is associated with a less-negative subsequent return-memory
budget than exact-pre-mask matched attempted-but-unchanged controls.

This is a non-circular, finite-horizon structure--return-memory association.
It does **not** identify a lag-resolved \(Q_{\rm tr}\), predict held-out
\(C_{\rm dyn}\) or MSD, establish unique causality, or support \(D_\infty\).
The mixed secondary direct contrast is non-decisive. T023 is frozen; its scope,
raw packet, reduction, and claim must not be expanded or reinterpreted.

### T024 fixed-origin \(Q_{\rm tr}\) closure — completed, INCONCLUSIVE

T024 preregistered a passive, post-renewal/pre-walker, fixed-origin local
transition-kernel overlap \(Q_{\rm tr,r}(\ell)\), measured without opening
velocity data, and the no-fit predictor
\[
\widehat C_{\rm dyn,r}(\ell)=Q_{\rm tr,r}(\ell)\,\overline C_{\rm fr}(\ell).
\]
Its 36-record raw archive (SHA-256
`10cdf7fc94feca7b696eb5f141193ac5d0bdadb243bdb76ac86740aae6911fbc`) and
132-payload metadata/byte-count/hash manifest were independently verified.
The one-shot wrapper used only held-out dynamic IDs 107--112 and frozen IDs
201--206 at each occupancy; development IDs 101--106 were excluded. Recorder
invariance, phase ordering, structural-only reduction, allowlist, and
one-shot-refusal contracts passed (21 focused tests).

The frozen 2,000-draw paired run-ID score gives
\(f_{\rm pred}=1.000\): at both \(p=0.30\) and \(p=0.45\), the held-out
lag-resolved predictor is more accurate than the frozen-correlation baseline
under the specified weighted correlation-curve score. The actual response
Green--Kubo/direct-MSD checks pass (paired \(|z|=0.727\) and \(1.772\)), so
the response pipeline is technically adequate. However, the predicted
Green--Kubo MSD disagrees strongly with direct MSD (paired \(|z|=17.563\) and
\(15.326\)). The frozen disposition is therefore **INCONCLUSIVE**, exactly as
specified: it cannot be PASS despite \(f_{\rm pred}=1.000\).

**Scientific interpretation:** T024 establishes finite-horizon, held-out
predictive information in this walker-centred structural observable for
\(C_{\rm dyn}\), relative to leaving the frozen correlation unchanged. It
falsifies or limits the particular fixed-origin multiplicative representation
as a full signed-Green--Kubo/MSD closure at the two preregistered conditions.
It does not falsify the broader return-memory mechanism or T023's
event-conditioned structure--return-memory association. The missing physical
quantity is the coupling between a local renewal event and the moving walker's
subsequent, path-conditioned signed return correlations; fixed-origin
overlap alone does not retain that information.

**Next action status:** do not run a successor automatically. The sole
scientifically motivated candidate for human authorisation is one bounded,
held-out event-rate-weighted Green--Kubo accounting test that asks whether the
T023 changed-mask versus exact matched-control difference quantitatively
accounts for the dynamic--frozen finite-horizon correlation budget and direct
MSD. This would test the missing path-conditioned coupling rather than fit or
redefine \(Q_{\rm tr}\).

### T025 event-rate-weighted Green--Kubo accounting — frozen INCONCLUSIVE; technical protocol qualification

T025 preserved the intended staged blind sequence. The prospective raw packet
was locked at `622ec10aa956f8c6dbd256a63ef815ffd547ad38`; its archive SHA-256
is `0f8912f22e727710b2988b55c662d11de963e32cc7a31608d0ee27d50f517017`.
Development-only \(\delta[m]\) was then locked at
`bae3872c049d39775cb8424a13b87b17d3e21098` (artifact SHA-256
`a87773269953a092384035ea285f0cf96f7d6a96658f4fb9916c5616bfed9983`), and
held-out event-only \(P[r]\) at `56426653c1c695cd850a8503cdca285eb449c61e`
(artifact SHA-256 `e055708e3a1b9b627de6cd6c717033ee2215fc2111d0c5a9dde6852b576c7566`).
Only after those locks were held-out and static velocity payloads accessed by
the final lock `bda06371388bda35a524fcbcf24b1f19ce1e0797` (final artifact
SHA-256 `2c61a9e6fc3d92d895d2cd3d08d110d59188edc89e0c519de0e3ba1daeab1fc2`).
The final provenance allowlist contains exactly the 24 permitted velocity
members. Thus the access and hash provenance audit passes.

The final numerical result remains **INCONCLUSIVE**, as frozen: at \(p=0.30\),
\(\overline P=1.60149\), \(\Delta B=3.59164\), \(z_B=0.251\),
\(\Delta M=15.06095\), and \(z_M=24.086\); at \(p=0.45\),
\(\overline P=1.37357\), \(\Delta B=28.30909\), \(z_B=5.202\), and
\(\Delta M=31.04207\), \(z_M=14.495\). The code-level disposition is
INCONCLUSIVE because the dynamic direct/Green--Kubo reconstruction at
\(p=0.45\) gives \(z=2.897>2\).

However, this final response is **not a fully preregistered uncertainty
calculation**. The preregistration requires each bootstrap draw to resample
development, held-out dynamic, and static IDs and recompute \(\delta[m]\) and
\(P[r]\). The final reducer instead resamples only held-out dynamic/static
runs while treating the locked \(P[r]\) values as fixed. Consequently, its
reported residual \(z_B\) and \(z_M\) values cannot support a preregistered
PASS or FAIL inference. Moreover, its direct MSD and return-budget averages
use the \(T-H+1\) origins appropriate to a length-\(H\) window, whereas its
correlations at lag \(\ell\) use \(T-\ell\) origins. Those unequal finite-record
weights make the reported direct/Green--Kubo residual nonzero by construction;
the \(p=0.45\) reconstruction failure is an estimator/protocol concern, not
evidence for a physical discrepancy or a finite-sample fluctuation to be
interpreted mechanistically.

**Scientific interpretation:** T025 neither overturns T023 nor supplies a
validated global accounting closure. T023 remains the bounded association of
walker-centred mask change with subsequent return-memory release. T025 shows
only that multiplying event frequency by an average immediate response has not
yet been validated as an account of the full correlation budget or MSD; it
omits the instantaneous term and potentially path- and history-conditioned
return-memory contributions. No manuscript mechanism claim, quantitative
failure claim, or successor test is authorised. A human decision is required
before any separately versioned technical-validation or physical follow-up.

### T025-C separately versioned technical correction — technical PASS; qualified reanalysis

The human-authorised correction at `9bd2b652ca4f34542c88b68007551df6e69269d3`
is directly based on this reviewed state and adds only
`experiments/T025_technical_correction_spec/`. It preserves every original
T025 raw/result artifact and SHA-256. Its separate reducer verifies those four
source hashes, performs the originally specified 2,000-draw independent
development/held-out/static run bootstrap, and reconstructs the finite-record
MSD from matched displacement windows. All 2,000 draws are valid at both
occupancies; the maximum per-run direct-versus-matched reconstruction residual
is \(2.132\times10^{-14}\). The 12 correction tests and the 17 original T025
tests pass.

This resolves the two technical defects, but it is a **corrected reanalysis of
already inspected data**, not a new pristine held-out experiment. The original
T025 disposition remains INCONCLUSIVE. The qualified corrected accounting is:

| occupancy | \(H\Delta C_{\rm window}(0)\) | \(\Delta B\) | \(P\) | \(\Delta B-P\) | conclusion |
| --- | ---: | ---: | ---: | ---: | --- |
| \(p=0.30\) | 11.33644 | 3.72818 | 1.60189 | 2.12629, \(z=0.294\) | immediate event prediction is compatible with the signed return budget, not established as a closure |
| \(p=0.45\) | 3.11494 | 27.88394 | 1.37018 | 26.51376, \(z=5.257\), same sign in all draws | immediate event prediction is insufficient for the signed return budget |

The direct-MSD residuals are larger because the event-only predictor excludes
the measured instantaneous contribution. Adding that contribution is reported
only as the labelled auxiliary comparison
\(\Delta M-[H\Delta C_{\rm window}(0)+P]\); it equals \(\Delta B-P\) by the
matched-window identity and is not an augmented event-only PASS. Thus T025-C
does not establish a general event-rate-weighted Green--Kubo/MSD closure across
the two occupancies. It strengthens the conclusion that an immediate local
event response alone misses a large \(p=0.45\) return-memory contribution.

**Next decision:** no new physical task is authorised automatically. If the
program is to seek a quantitative closure in a justified working domain, the
sole bounded candidate is that correlated sequences of walker-local mask
changes, rather than isolated immediate events, carry the missing signed
return budget. The added physical degree of freedom would be the local
renewal-event history over the return window (for example, time since the
preceding changed-mask event). Because the existing packet identifies this
candidate and its likely \(p=0.45\) working region, a confirmation requires a
new, independent preregistered packet within the fixed range. This proposal
requires a human decision and must not be launched automatically.

### T026 ordered-event interaction accounting — independently reviewed INCONCLUSIVE

The authorised Section-J replacement was completed once at \(p=0.45\), with
\(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\), \(H=256\), 64 walkers,
512 burn-in steps, and 1,024 recorded steps. Its disjoint 18-record packet
(six development dynamic, six confirmation dynamic, and six static-reference
records) is archived at
`experiments/T026_ordered_event_interaction_accounting/data/t026_raw.tar.gz`.
Independent review verified the 3,461,266-byte archive SHA-256
`0f029e1705fc72b1acd186b3fa0ca96eed3285083a68873fce72f212f086862d`, all
66 manifest file hashes, and all 12 T026 accounting/staging contracts.

The authoritative result is the result-only corrected three-population
bootstrap in `results/FINAL_RESPONSE_BOOTSTRAP_CORRECTED.json`; it was
independently rerun byte-for-byte. The correction propagates development,
confirmation, and static run uncertainty without changing raw data or velocity
metrics. The immediate residual is robustly positive, \(17.2233\) with
\(z=6.056\), but the overlapping ordered-pair correction leaves \(16.7761\)
with \(z=4.791\). Its 95% explained-residual interval
\([-0.1639,0.2803]\) is neither the preregistered PASS nor FAIL outcome, and
the timestamp-permuted exposure control does not discriminate the correction.
Matched-window identities are exact.

Thus T026 is a technical/accounting PASS with a scientific **INCONCLUSIVE**
outcome. It limits this pair-truncated candidate only; it neither supplies a
quantitative structure--dynamics closure nor contradicts T023's finite-horizon
structure--return-memory association. The missing independent quantitative
closure remains a BLOCKING issue for a mechanism-level PRL claim. No successor
packet, fitted term, parameter change, T025-C repetition, dataset expansion,
or manuscript consolidation is authorised. Any new physical direction now
requires a genuine human decision.

T027 subsequently decomposed the same T026 packet without new trajectories.
With the exhaustive E/U/R partition and a three-population bootstrap, the
anchored balance is \(\Delta b=19.2775\) [14.1253,24.7315] and reconstructs
as \(T+U_{\rm background}+R+\epsilon_b\), with numerical
\(\epsilon_b=0\). All 16 masks are supported, so the separate support
convention difference is also zero. The dominant omitted balance is the
attempted-but-locally-unchanged renewing background,
\(U_{\rm background}=16.6314\) (95% interval [11.7039,21.7615]); the
transfer discrepancy is \(T-P_{\rm imm}=0.8835\) [-0.4677,2.1991], not a
support effect. The locked pair increment leaves
\(\Delta S-P_{\rm pair}=16.8526\) [11.6050,22.2076]. This identifies a
bookkeeping gap, not a mechanism; no higher-order event model, successor
packet, or manuscript work is authorised without a human decision.

### T028 matched-state continuation/freezing pilot — limited result, no closure

Human authorisation permitted one capped six-parent matched-state pilot at the
same \(p=0.45\), \(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\), and
\(H=256\) conditions. Its selection, weights, bootstrap seed, and exploratory
anchored-\(b\) resolution criterion were locked before continuation outcomes.
The final technical V2 lock preserves those fields and all 96 selected U
origins exactly, while adding all 64 walker positions to each post-step
checkpoint. This correction is essential to preserve the unified RNG stream
when A continues normal renewal and B freezes future renewal; all 96 V2
checkpoints replay exactly.

The primary matched A--B anchored result is \(-40.1589\) with 95% interval
\([-320.1378,241.5858]\), so it is **UNRESOLVED** under the locked criterion.
The direct finite-window decomposition is exact, \(A-C=(A-B)+(B-C)\), but it
does not identify a causal mechanism: for \(S(H)\), A--B is \(38.5256\)
\([29.8098,47.3835]\), B--C is \(-14.6820\)
\([-21.4405,-7.9331]\), and A--C is \(23.8436\)
\([17.9726,29.6772]\). These conditional, nonstationary bookkeeping results
neither supply the independent quantitative structure--dynamics closure nor
support \(D_\infty\). No successor, model extension, parameter change, or
manuscript work follows automatically; further physical direction remains a
human decision.

### T029 existing-data synthesis — target fixed, predictive closure absent

The reviewed T026--T028 non-manuscript evidence is integrated without changing
historical outcomes. T027 remains an exact `p=.45`, `H=256` bookkeeping
diagnosis; its dominant `U_background` is not causal identification. T028
retains exact nonstationary fork identities but its locked primary anchored
`b(H)` A--B contrast is **UNRESOLVED**. Neither result represents the
slow-renewal crossover.

The original manuscript `p=.38` transport curve is traced to immutable
pre-merged initial-time MSD and derived-alpha files in `data/dynamic_pilot/`.
For `tau_bond=10^5`, the stored alpha minimum is `.1148122` at `t=1533` and
first stored recovery to .8 is `t=92137`. The target is the initial-time
dynamic MSD at this one point over `10^3<=t<=10^5`, relative to the operational
quasi-static initial-time reference. This is not an existing-data prediction:
the historical files retain no run IDs, velocities, bond configurations,
structural checkpoints, or correlation budget. The single proposed study and
independent confirmation rule are in `experiments/T029_existing_data_synthesis/EVIDENCE_MAP.md`.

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
