# Simulator audit: dynamic PBC local-MC code

## Provenance

The original audited read-only source was `/Users/fanwenyue/Desktop/localmc_pbc_cpp no_analysis/main_localmc_pbc.cpp`. Its repository-local pristine reference baseline is `simulation/dynamic_pbc/reference/main_localmc_pbc_original.cpp`.

SHA256: `920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`.

The repository-local reference is immutable: it is a byte-identical archival baseline for the regression test and **must not be edited**. The automated test verifies its SHA256 before compiling it.

## Exact model operations found in source

- **Bond layout and initialization:** `edges[i*M*2+j*2+dir]`, `dir=0` east and `dir=1` south. `build_edges` independently draws every stored edge open with probability `p` (`uni(rng) < p`; source lines 205--213).
- **Renewal operation:** `local_mc_update` samples Poisson `k` with mean `2*M*M/tau` when `tau>0` (lines 223--241 and 682--686). Each selected edge is uniform; an open edge closes with probability `gamma*(1-p)`, while a closed edge opens with probability `gamma*p`. This is the general state-dependent stochastic update rule, and an edge can be selected multiple times in one walker step. All production simulations here use `gamma=1`; in that case, `P(b_new=1 | b_old=1)=p` and `P(b_new=1 | b_old=0)=p`. Therefore every selected bond update at `gamma=1` is distributionally a fresh `Bernoulli(p)` redraw, independent of its previous state.
- **Step ordering:** source lines 747--762 renew bonds first (when positive mean), then update all walkers, then optional accumulators/ensemble MSD.
- **Walker transition:** the walker sees its four incident bonds, stays when degree `k=0`, otherwise uses one draw to choose each open direction with probability `1/k` (lines 274--308). This is degree-normalized hopping.
- **Coordinates:** `pi,pj` are wrapped modulo `M`; `wdx,wdy` are unwrapped displacement increments (lines 245--308).
- **RNG/seeds/shared history:** each run has one `std::mt19937_64`, seeded by a splitmix64-style hash of seed base, `M`, rounded `1000*p`, literal `tau`, and 1-based run index (lines 626--642). `--static` suppresses renewal but deliberately retains the literal `tau` in this hash. Consequently, the D001 exact-static and `tau=100` pilot executions with the same run ID have the same legacy seed value; they are paired/common-random-number controls across those conditions. Walkers share both one RNG and one evolving lattice, so they are not independent runs. For T002 uncertainty estimates, independent run IDs are the top-level independent samples within each condition; individual walkers must not be treated as independent runs.
- **Static path:** existing `tau<=0` makes zero renewal mean and keeps the walker rule. D001 exposes an explicit `--static` instead of using an enormous tau proxy.

## Recorder invariance contract

Selected walker IDs are deterministic ascending indices. The recorder will only difference pre/post `wdx,wdy`, will contain no random distribution/RNG reference, and will not change edge or walker arguments/order. Disabled recording must reproduce legacy scientific outputs exactly.
