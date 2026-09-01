# T002 Dynamic Green--Kubo Pilot

## Scientific question

Do stationary velocity correlations, direct multi-origin MSD, and the discrete
Green--Kubo reconstruction agree for the renewing bond-percolation walker before
any structural-memory model is attempted?

## Pilot design

The pilot uses M=100, p=0.38, gamma=1, 64 walkers per simulation, and eight
independent run IDs for each condition. Only the first 16 walker streams are
recorded after a 2,048-step burn-in for a 4,096-step stationary window. The
outer statistical replicate is the run ID: walker streams within a run share a
lattice/RNG history and are never counted as independent runs.

Conditions are exact --static (tau=100 retained in the seed hash), dynamic
tau_bond=100, and the technically feasible fast-renewal benchmark tau_bond=10.
The compile-time source identifier is immutable integrated commit
b119684905ff497460881cca964a90167dbcfa82; analysis rejects missing or
mismatched identifiers. Each raw velocity.bin and metadata.json has a SHA256 in
data/processed/provenance.json.

## Measured quantities

For velocity v_t=(dx_t,dy_t), the per-run stationary correlation is
C(s)=<v_t . v_(t+s)>, and the direct stationary MSD is
<|r_(t+s)-r_t|^2>, each average extending over stationary times and recorded
walkers within a run. The reconstructed discrete Green--Kubo MSD is

MSD_GK(s)=s C(0)+2 sum_(u=1)^(s-1) (s-u) C(u).

The finite-lag Green--Kubo diffusion estimate is
D_GK(256)=[C(0)+2 sum_(u=1)^256 C(u)]/4, while D_MSD is one quarter of the
least-squares direct-MSD slope over lags 128--256. In 2D the factor is four
because MSD ~ 4Dt.

## Reproduction

Run from the repository root:

~~~
bash experiments/T002_dynamic_green_kubo_pilot/run_pilot.sh
~~~

It refuses to overwrite raw trajectories. The numerical review packet is
REVIEW.md, with aggregate tables in tables/.

## Limitations

This is a smallest adequate pilot, not a thermodynamic-limit transport result.
tau=10 is fast relative to the tau=100 target but is not an instantaneous
independent-lattice redraw. The finite correlation cutoff (256) and eight outer
replicates limit the precision of the diffusion comparison.

The exact static control also exposes an intrinsic discrete-time bipartite
parity structure: its C(1) is negative while even-lag correlations remain
positive at lag 256. A raw finite-cutoff Green--Kubo integral therefore does
not equal the static long-lag MSD slope. This is reported as evidence requiring
an explicit static Green--Kubo regularization decision, not as an escape or
structural-memory effect.
