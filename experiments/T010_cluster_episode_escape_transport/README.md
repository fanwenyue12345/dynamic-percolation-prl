# T010: cluster-episode escape transport

## Scientific question

Can a walker-centred sequence of frozen reference-cluster episodes provide an
independently measurable transport clock in the dynamic PBC model?

## Scope and boundary

This task is limited to (M=200), (p=0.38), (gamma=1), and
\(\tau_{\rm bond}=10^3,10^4\).  T007/T008 single-event interventions and the
ineligible T009 spectral comparison remain closed.  This first T010 handoff
implements and validates the clock, runs an outcome-blind scout, and freezes
Phase B; it does not generate or analyse production transport outcomes.

## Episode timing convention

At (t=0), the reference component is constructed from the initialized bond
configuration and the initialized walker position.  At each later integer
time, the simulator renews bonds, updates walkers, and only then tests whether
the updated walker position lies outside its fixed reference set.  On escape,
the next reference component uses that same post-renewal/post-walker bond
configuration.  Bond changes and changes to the instantaneous component alone
do not terminate an episode.

## Reproduction

Run all clock and legacy-invariance checks:

```bash
simulation/dynamic_pbc/tests/run_tests.sh
```

The exact scout and subsequent frozen Phase-B commands are recorded in
`PREREGISTRATION.md` after the blind scout is complete.
