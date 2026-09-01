# Dynamic PBC simulator audit for D001

## Source and scope

The audited, immutable source is
`/Users/fanwenyue/Desktop/localmc_pbc_cpp no_analysis/main_localmc_pbc.cpp`.
Its SHA256 is
`920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d`.
`main_localmc_pbc_t002.cpp` is a copied, instrumented derivative; the source
directory has not been changed.

## Lattice and initial state

The periodic square lattice stores the two directed representatives of each
undirected nearest-neighbour bond: East `(i,j)->(i,j+1 mod M)` and South
`(i,j)->(i+1 mod M,j)`.  Thus there are exactly `2 M^2` stored bonds.  At the
start of every run, every stored bond is independently open with probability
`p`, using a `uniform_real_distribution<double>(0,1)` and the strict condition
`u < p`.

The source builds a list of sites with degree at least one in that initial
bond state, then places each walker uniformly on that list.  It aborts if every
site is isolated.  All walkers in a run are therefore coupled to the same
initial bond realization and, subsequently, to the same evolving lattice.

## RNG and seeds

Each independent run owns one `std::mt19937_64`.  The seed is a splitmix64
finalizer applied to the XOR combination of `seed_base`, `M`,
`round(1000 p)`, `tau_bond` (`flip_every` in the source), and the one-based
run id.  Initial bond draws, initial walker-site draws, bond renewals, and
walker choices consume that one stream in source order.  Walkers are not
independent statistical runs: they share lattice history and RNG stream.

## Per-step update order and renewal rule

At every integer walker step, the source first performs a local bond update
and then updates walkers in array order `a=0,...,N-1`.

For `tau_bond > 0`, the number of selected stored directed East/South bonds is
`k ~ Poisson(2 M^2 / tau_bond)`.  Each of the `k` selections picks one of the
`2 M^2` stored bonds uniformly, with replacement.  A selected open bond is
closed with probability `gamma (1-p)`; a selected closed bond is opened with
probability `gamma p`.  This is a local Markov update, not a deterministic
flip.  For the pilot's `gamma=1`, each selection is independently redrawn
from `Bernoulli(p)`: its final open probability is `p` whether it was open or
closed before selection.  For general `gamma != 1`, an unconditional Bernoulli
redraw is false; the stated local Markov rule applies.  Repeated selection in
one step is allowed.  At `k=0`, no bond-selection or renewal draws occur and
the bond array is unchanged.

For `tau_bond <= 0`, `n_update_mean` is exactly zero, the bond-update function
is skipped, and no renewal RNG calls occur.  This is the exact frozen-network
control; walker dynamics are otherwise identical.

## Walker rule and coordinates

For walker `(i,j)`, the code reads the East, West, South, and North incident
bonds.  With degree `k`, it stays put when `k=0`; otherwise it samples one
open incident bond uniformly via `u*k` and moves along it.  This is the
degree-normalized, non-lazy hopping rule.  Wrapped coordinates `pi,pj` always
remain in `[0,M-1]`.  Unwrapped displacement arrays `wdx,wdy` change by
exactly one signed lattice unit for a successful horizontal/vertical hop and
do not change for a degree-zero stay.  The source's naming follows the legacy
convention: East/West increment/decrement `wdx`, while South/North
increment/decrement `wdy`.

## D001 preservation rule

The recorder is observational: after `walkers_step` has used all required RNG
draws, it stores `wdx_after-wdx_before` and `wdy_after-wdy_before` for the
selected walkers/times.  It makes no RNG calls, never changes the update order,
and cannot alter bonds, positions, displacements, or transition probabilities.
