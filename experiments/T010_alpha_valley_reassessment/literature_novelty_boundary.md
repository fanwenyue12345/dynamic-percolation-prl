# Literature novelty boundary

The literature question is whether a Green--Kubo cancellation law for the
*full alpha valley* is already contained in known dynamic-percolation crossover
scaling.  The answer is no for the exact kinematics, and not established for a
new common law.

Vočka's annealed-lattice analysis treats local bond reorganization, derives a
renewal-rate-dependent rearrangement time, predicts crossover to normal
diffusion in the slow-reorganization regime, and obtains scaling relations for
the diffusion coefficient.  It also identifies singly connected bonds as
important to transport.  Those are the right precedents for a renewal-driven
crossover and for scaling of a transport coefficient, not a demonstrated
collapse of the entire finite-time velocity-correlation sum or of
\(\alpha(t)\).  Source: R. Vočka, *Transport on an annealed disordered
lattice*, Phys. Rev. E **60**, 3516 (1999),
https://doi.org/10.1103/PhysRevE.60.3516.

Earlier dynamic-bond-percolation work likewise supplies the established
long-time physical backdrop: temporal reorganization can restore normal
diffusion on observation times long relative to a renewal scale.  It does not
by itself supply a condition-independent transient memory function.  Source:
S. D. Druger, A. Nitzan, and M. A. Ratner, *Dynamic bond percolation theory: A
microscopic model for diffusion in dynamically disordered systems. I.*, J.
Chem. Phys. **79**, 3133 (1983), https://doi.org/10.1063/1.446144.

The exact identities in `exact_theory.md` are therefore not a novelty claim;
they are stationary discrete-time bookkeeping.  A genuine advance would have
required a precommitted shared \(\Phi(t/t_m)\) to predict a held-out full alpha
curve, its minimum, and the long-time residual with independent-run
uncertainty.  That would be stronger than reporting crossover scaling because
it would constrain the whole accumulated return-correlation history, rather
than one crossover time or a diffusion coefficient.

T010 does **not** establish that advance.  The frozen holdout fails even under
a favorable finite-tail normalization, and the inventory supplies no validated
\(D_\infty\).  Thus the manuscript may discuss known dynamic-percolation
crossover only with appropriate citations; it must not claim a universal or
renewal-governed Green--Kubo cancellation law, nor suggest that the alpha
valley has a new causal explanation.
