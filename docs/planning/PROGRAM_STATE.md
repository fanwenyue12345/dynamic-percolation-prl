# Dynamic Percolation Paper II — Canonical Program State

Last updated: 2026-09-03

## Central question

**HOW DOES DYNAMIC NETWORK RENEWAL TRANSFORM THE FROZEN RETURN-CORRELATION STRUCTURE?**

The authoritative theoretical route is:

`exact dynamics -> Green--Kubo -> frozen negative return-correlation cancellation -> renewal-modified correlation structure -> transport-memory transfer -> C_dyn -> finite-time MSD and D_infinity`.

The real-space cluster-escape account is a later, independent coarse-grained
interpretation of the same restored transport. It is not the primary trunk of
the paper and cannot replace the unresolved correlation-function bridge.

## Established foundations

- **T001 — static finite-cluster spectral / Green--Kubo validation:** exact
  finite-cluster spectral identities were validated. Static localization is
  understood as cancellation of the positive instantaneous step contribution
  by negative return correlations, including the bipartite/parity-sensitive
  finite-cluster structure. This establishes the frozen reference language;
  it does not specify how renewal changes that memory.
- **D001 — simulator provenance and instrumentation:** the dynamic-PBC
  pipeline is technically validated. It is data infrastructure, not a
  transport or mechanism result.
- **D000 — historical dynamic data:** retained as audited historical context,
  not as a replacement dynamic-transport measurement or theory result.
- **T002 — finite-time stationary Green--Kubo/MSD reconstruction:** the
  Fejer finite-horizon reconstruction agrees with its matched direct-MSD
  endpoint across the frozen and two dynamic controls. This establishes the
  measurement framework for finite-time correlation and MSD comparisons, not
  an asymptotic diffusion coefficient or a dynamic-memory transfer law.
- **T010 — bounded real-space cluster-episode closure:** at the frozen
  conditions `M=200`, `p=0.38`, `gamma=1`, `H=100000`, and
  `tau_bond={1000,10000}`, the censoring-aware, run-ID-bootstrap episode
  closure agrees with direct finite-horizon transport when walker-local
  lag-32 increment correlations are retained. Escape episodes are therefore
  not independent: directional memory survives between episodes and enters
  through the correlation factor. This is a bounded closure, not a universal
  escape law, asymptotic `D_infinity`, or the requested microscopic
  correlation-transfer explanation.

## Supporting and noncentral records

- **T011 — run-resolved alpha/EMSD material:** preserved as supporting
  finite-time diagnostic material. It is not the primary theoretical bridge
  and does not establish an alpha-controlled mechanism.
- **T013 — preregistered block-slope alpha diagnostic:** valid negative
  result for its own frozen two-decrease/two-recovery criterion. It is a
  supporting NO-GO, not a reason to retune alpha definitions or a challenge
  to T001, T002, or T010.
- **T014 — original-manuscript alpha-estimator validation:** the exact legacy
  estimator and run-ID-only simultaneous test failed at both permitted tau
  conditions. The estimator audit is retained; no statistically resolved
  alpha-valley mechanism claim follows.
- **T015 — cluster-resolved escape/exploration packet:** provides censored,
  finite-horizon, size-conditioned escape summaries, independently sourced
  support-limited static exploration clocks, displacement scales, and
  correlation factors only in resolved bins. It is descriptive evidence for
  the later real-space interpretation, not a central size/tau law or a
  correlation-transfer result.
- **T016 — bounded escape-law discrimination:** its three pre-sealed,
  zero-parameter finite-horizon escape-clock candidates were all falsified in
  the eligible rows. This rules out that compact candidate family; it neither
  selects a replacement law nor changes the primary Green--Kubo route.

## Unresolved scientific bridge

The following are not established and define the next theory program:

1. **`C_fr -> C_dyn`:** the lag-, parity-, mode-, or local-kernel-resolved way
   in which renewal changes the frozen negative return-correlation tail.
2. **`Q_tr`:** a stable transport-memory transfer object. It must be inferred
   from correlation information, not assumed to be a scalar exponential or
   fitted until it looks successful.
3. **Predictive transport:** whether a validated transfer description predicts
   held-out `C_dyn`, the cumulative Green--Kubo sum, finite-time MSD, and then
   a supported long-time transport quantity.
4. **Correlation/escape bridge:** the quantitative relation, if any, between
   return-memory weakening / `Q_tr` and T010's escape statistics plus
   inter-episode correlation factor. Equivalence is a target to test, not an
   assumption.

## Current blocked next task

**T017 — Dynamic Return-Memory Transfer and `Q_tr` Identification**

Status: **BLOCKED — no analysis may start** until independent review audits
which already stored T002, T010, and T011 trajectories/observables can support
the first negative-tail calculation without new simulation.

When unblocked, the first deliverable is descriptive and run-ID-resolved:
`C_fr(k)`, representative `C_dyn(k;tau_bond)`, `Delta C(k)`, and cumulative
`S(T)=C(0)+2 sum_{k=1}^T C(k)`, with explicit separation of short lags,
negative return tail, parity effects where relevant, and long-lag
finite-statistics limits. Only after that audit may the smallest defensible
`Q_tr` representation be tested. It must be judged by predictive transport
information not used to define it.

## Resource and claim discipline

No new alpha-valley optimization, escape-rate fitting, broad tau/p scans, or
new trajectories are authorized by this state document. Any proposed new data
must first identify the missing observable, demonstrate why existing records
are insufficient, and state the smallest dataset and expected cost. The
strongest current route-level claim remains conditional: renewal may restore
transport by weakening frozen return-memory cancellation, but the data have
not yet established the transfer mechanism or a predictive closure.

## Provenance discipline

Every future T002-derived production trajectory must embed an immutable
`D001_SOURCE_CODE_ID` (integrated Git commit or full source hash), its compile
command, configuration, run ID, and trajectory SHA256; the fallback
`unversioned-build` is not acceptable. Run IDs, rather than walkers sharing a
lattice/RNG history, remain the independent uncertainty replicates.
