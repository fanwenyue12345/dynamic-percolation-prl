# Projection-Renewal Theory Design

## Decision

Use the projected walker dynamics and cluster-sensitive renewal as the single main theoretical line of `apssamp.tex`. Frozen-cluster random-walk theory is retained only as the derivation of the confined-exploration contribution; it is not presented as a competing article-level theory.

## Main-text structure

Insert a `Theory framework` section between Model and Results with two subsections.

1. `Projected dynamics and cluster-sensitive renewal` states that the joint variable `(X_t,b_t)` is Markov, whereas the position marginal inherits a memory kernel after the bond field is projected out. It defines the sensitivity-filtered renewal time `tau_ren(C,x)` and competition parameter `Lambda(C,x)`.
2. `Confined exploration as the frozen-cluster limit` states that a finite frozen cluster produces a spectral sum of relaxations, so the KWW term is an ensemble-level envelope. It introduces the effective MSD closure, with the confined KWW part and the renewal-induced linear tail.

## Appendix structure

Appendix A derives the exact single-bond heat-bath correlation and the joint/projection master equation. Appendix B derives the finite-cluster spectral MSD and the critical cluster-scale mixture leading to `alpha=df/dw`. Appendix C derives the renewal-window expression for the long-time coefficient and its slow-renewal limit.

## Evidence language

The joint Markov formulation, single-bond correlation, and finite-cluster spectral representation are identified as exact for the stated model. KWW interpolation, independent renewal windows, and the compression of `tau_ren(C,x)` to one mean renewal scale are stated as effective closures to be tested by the later cluster-sensitivity data.

## Verification

Compile with `latexmk`, confirm all theory and appendix labels resolve, then render the Theory and Appendix pages to inspect equation layout and subsection hierarchy.
