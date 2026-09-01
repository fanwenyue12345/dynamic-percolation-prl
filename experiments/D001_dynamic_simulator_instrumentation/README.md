# D001: dynamic simulator instrumentation

## Scientific question

Can the dynamic PBC local-MC simulator be minimally instrumented to produce compact contiguous walker velocity data without changing its stochastic dynamics?

## Hypothesis

An opt-in recorder reading unwrapped displacements around the unchanged walker update can generate suitable T002 input while disabled-recording outputs remain identical to the original.

## Method and scope

The audited simulator is copied into `simulation/dynamic_pbc/`. D001 validates provenance, recorder invariance, binary reader, and exact static control, then runs only a small M=200, p=0.38 technical pilot. It does not interpret Green--Kubo observables or log full bond histories.
