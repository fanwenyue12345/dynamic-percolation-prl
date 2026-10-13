# Dynamic Percolation Paper II — Program State

## October 13 scientific framing correction (read first)

See [2026-10-13 dynamic-escape refocus](../discussions/2026-10-13_DYNAMIC_ESCAPE_REFOCUS_ZH.md). The September 16 nine-tau report already includes survival-shape/quantile-width variation, escape-fraction versus alpha, initial-size-resolved MSD recovery contributions, escape-age composition, and an unfitted 256-state dynamic first-exit result for s=2. The September 21 B/R instrumentation followed its explicit page-nine recommendation; it was not a new unrelated line of work.

The October 12/13 two-parameter gated model improves **mean first-exit time** errors versus perimeter-only gating (approximately 10–17% in its middle reported tau range), but it did **not** demonstrate correct sign reversal on the displayed check-run size-slope table: measured slope is +0.095 at tau=100 while gated slope is -0.084. Do not use the report's stronger claim that the reversal was predicted without this qualification. Its frozen-geometry inputs do not turn the nine-tau dynamic experiment into a static study.

**Primary target remains the dynamic constrained-to-recovered MSD/alpha behavior.** Gated escape is a bounded explanation of release timing; full survival distribution, escape-age composition and displacement memory/B/R are necessary to discuss its transport consequences. No follow-on experiments authorized by this documentation update.


Updated: **2026-10-12**. This document synchronizes reported local progress through October with the repository. It does not rerun analyses or retroactively change any experiment disposition.

The original 2026-09-07 program state is preserved byte-for-byte in [PROGRAM_STATE_asof_2026-09-07.md](PROGRAM_STATE_asof_2026-09-07.md). Current scientific context: [Chinese progress report](../discussions/2026-10-12_PROGRESS_REPORT_ZH.md). Evidence levels and missing artifacts: [source register](../discussions/evidence/2026-10-12/README.md).

## Current position

The project has progressed from initial-cluster first-exit statistics to size-resolved mean waiting, a reported gated-escape interpretation, and displacement-conditioned MSD modeling. The October re-verification has a completion report; it is not a pending first run.

Core chain: **cluster exploration and bond renewal → usable escape opportunities → first-exit time and displacement selection → subsequent signed displacement correlations → initial-time MSD.**

## Foundations retained

- T001: independently validated finite, non-wrapping static-cluster spectral/Green–Kubo foundation under its specified starting ensemble.
- D000/D001: historical curation and technically validated instrumentation/provenance; not mechanism validation.
- T002: finite-horizon stationary reconstruction convention, not an asymptotic diffusion or independent dynamic-law result.
- T023: bounded local-kernel-change/return-memory association; historical PASS unchanged.
- T024/T025 and subsequent early tests: retain their original limitations and INCONCLUSIVE/unresolved dispositions. Do not upgrade them using later first-exit results from a different parameter/time protocol.

## Progress ledger

| Work | Reported status | Supported scope / limitation |
|---|---|---|
| Three-tau first-exit comparisons | Archived in repository | p=.38, M=200; size clocks, survival and group contributions |
| Nine-tau mean/size analysis | Local completion reported | tau range100–10^6, 40runs×500 walkers each; mean-wait contribution shifts; complete local tables not uploaded here |
| step10 release-to-MSD model | Local comparison reported | Full release distribution gave limited improvement; not the same baseline as later proxy |
| 2026-09-21 B/R recorder and decomposition | Local completion reported | Exact trajectory bookkeeping and initial held-out modeling; identity accuracy is not predictive accuracy |
| 2026-09-23 gated escape | Local mechanism support reported | Size–tau ordering reversal and tau/tau_mix scaling; full definition/domain not independently checked here |
| 2026-10-08/09 re-verification | Completion reported via discussion recap | Kappa leak corrected, proxy labeled; one-tau conditional prediction improvement retained; long-age failure retained |
| 2026-10-12 progress sync | Documentation update | No new experiment, manuscript edit, simulation or external delegation |

## Most informative current model comparison

At p=.38, M=200, gamma=1, tau=1000, development IDs1–10 and check IDs11–20, recovery window[92,1295], the recap transcribes RMSE values of 26.743%, 7.489%, 17.954%, 3.372% for proxy/b-only/e-only/full. Kappa_dev≈0.02256 replaces check-derived≈0.02264. The corresponding reported long-window errors are 7.601%, 4.561%, 40.985%, 40.922%; long-window endpoints and uncertainties have not been recovered here.

The baseline is a measured-m_un proxy, not strict frozen spectral step10. The input-source report states m_un, b, e and kappa come from development runs; check first-exit times are allowed conditional inputs and check total MSD is scored. This is reanalysis of already viewed check data, not a fresh blind validation or prediction from p/tau alone. Original CSV/source artifacts were not re-read or recomputed in this synchronization; see the register before quoting precise values.

## Useful lead versus unresolved theory

Within this comparison, b (exit-time displacement selection) is the strongest individual correction. Gated escape offers the timing mechanism candidate. The missing bridge is to predict release statistics and displacement kernels from geometry/renewal, with a defined domain. Reliable long-age e, D_infty and cross-parameter transfer remain unresolved. Negative B·R is signed displacement cancellation, not an observed return probability.

## Authorization and scope

The user requested a full recap followed by a GitHub progress update, before deciding future research. No new scientific task is authorized by this update. Do not repeat completed size analysis or re-verification, force a universal collapse, add fitted rescue terms, launch new scans, rewrite the simulator, edit the manuscript, or resume Multica autonomously.

Historical production scope0.30≤p≤0.50 remains a constraint, not authorization to scan it. Finite non-wrapping and critical/wrapping objects stay distinct. Initial-time MSD, actual within-run weights, unwrapped displacement and independent-run uncertainty remain unchanged. PRL remains a target rather than a success claim.

The older [DECISION_LOG](DECISION_LOG.md), archived gate, and T-number records preserve earlier decisions. For this update read [2026-10-12_PROGRESS_SYNC_DECISION.md](2026-10-12_PROGRESS_SYNC_DECISION.md); do not infer current execution status from a historical plan date.
