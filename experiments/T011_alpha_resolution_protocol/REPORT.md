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

Reproduce the blind scout (without retaining an outcome file) with:

```bash
g++ -std=c++11 -O2 -Wall -Wextra -pedantic \
  '-DD001_SOURCE_CODE_ID="6b4c7e0"' \
  simulation/dynamic_pbc/main_localmc_pbc_t002.cpp -o /tmp/t011_alpha_cost_scout_simulator

/usr/bin/time -p /tmp/t011_alpha_cost_scout_simulator \
  --m 200 --p 0.38 --tau 1000 --gamma 1 --run 91 --max-time 100000 \
  --n-particles 64 --no-emsd --runs-dir /tmp/t011_alpha_cost_scout_tau1000
/usr/bin/time -p /tmp/t011_alpha_cost_scout_simulator \
  --m 200 --p 0.38 --tau 10000 --gamma 1 --run 92 --max-time 100000 \
  --n-particles 64 --no-emsd --runs-dir /tmp/t011_alpha_cost_scout_tau10000
```

## Frozen design

The protocol fixes 32 new run IDs (101--132) per tau, direct EMSD sampling
through `H=100000`, 64 within-run walkers, equal run-level curve aggregation,
10,000 whole-curve run bootstraps, pointwise bands for reported curves, and a
max-T simultaneous criterion over all 16 predeclared decrease/increase
contrasts.  The exact definitions are in `PREREGISTRATION.md`.

## No outcome statement

No T011 production curve or alpha outcome has been viewed.  No alpha decision
has been made.  T010 remains untouched.

## Deterministic inference implementation

`scripts/aggregate_alpha.py` freezes the `random.Random(20260902)` bootstrap,
the `(n-1)p` linear percentile convention, common-grid/positive-MSD guards,
and the all-16-contrast max-T lower-bound construction.  Its synthetic tests
verify that resampling selects complete run-level curves only and that the
simultaneous bound is stricter than an uncorrected pointwise bound in a
constructed multiple-contrast case.  This implementation was tested without
loading any production curve.
