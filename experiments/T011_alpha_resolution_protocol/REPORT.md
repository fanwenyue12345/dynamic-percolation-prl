# T011 outcome-blind design report

## Scientific question

Resolve whether the direct-MSD logarithmic slope has a sustained decrease then
later increase, using new independent runs and a criterion that cannot be
satisfied by an adjacent-sample extremum.

## Outcome-blind scout

Only runtime was measured.  The audited simulator was run at the frozen lattice
size, horizon, and 64 walkers with `--no-emsd`; no curve, alpha, transport, or
episode output was generated.  Wall times were 0.83 s at tau=1000 and 0.15 s
at tau=10000.  These cost-only checks support the fixed 32-run-per-condition
design and did not enter any physical decision.

## Frozen design

The protocol fixes 32 new run IDs (101--132) per tau, direct EMSD sampling
through `H=100000`, 64 within-run walkers, equal run-level curve aggregation,
10,000 whole-curve run bootstraps, pointwise bands for reported curves, and a
max-T simultaneous criterion over all 16 predeclared decrease/increase
contrasts.  The exact definitions are in `PREREGISTRATION.md`.

## No outcome statement

No T011 production curve or alpha outcome has been viewed.  No alpha decision
has been made.  T010 remains untouched.
