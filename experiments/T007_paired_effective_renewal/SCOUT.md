# T007 effect-blind event-count scout

## Scientific question

Which predeclared production-scale manuscript-regime conditions contain enough
walker-centred gain, loss, and neutral renewal opportunities to support a
bounded paired intervention?  This scout does not compute an intervention
branch or any displacement, escape, MSD, or return-memory outcome.

## Fixed scout method

For each condition, an `M=200`, `gamma=1`, 64-walker production trajectory
was equilibrated for 2,000 steps and counted for 2,000 further steps.  The
unmodified local-MC stream was sampled deterministically at one of every 256
successful selected-bond flips.  A target walker is selected from the existing
64 walkers by a deterministic `(time, update-index)` map.  For that walker,
the exact pre/post connected components define gain, loss, and neutral without
a fitted threshold.  Sampling affects only which events are classified; it
does not alter the trajectory.

## Counts

| condition | classified flips | gain | loss | neutral |
| --- | ---: | ---: | ---: | ---: |
| `p=0.38, tau_bond=100` | 2,936 | 1 | 0 | 2,935 |
| `p=0.38, tau_bond=200` | 1,465 | 0 | 1 | 1,464 |
| `p=0.50, tau_bond=100` | 3,138 | 283 | 261 | 2,594 |
| `p=0.50, tau_bond=200` | 1,557 | 141 | 140 | 1,276 |

## Pre-outcome condition selection

The `p=0.38` candidates are excluded solely because the blind scout cannot
support separate gain and loss estimates.  Stage A will use the two selected
production conditions `(M,p,tau_bond,gamma)=(200,0.50,100,1)` and
`(200,0.50,200,1)`.  This is a feasibility choice based solely on event counts;
no dynamical outcome has been inspected.

## Reproduction

```bash
g++ -std=c++17 -O3 -Wall -Wextra -pedantic \
  experiments/T007_paired_effective_renewal/t007_intervention_runner.cpp -o /tmp/t007_scout
/tmp/t007_scout --scout --output experiments/T007_paired_effective_renewal/data/scout/M200_p050_tau100_run01 \
  --m 200 --p 0.50 --tau 100 --gamma 1 --run 1 --burn-in 2000 --steps 2000 \
  --n-walkers 64 --seed-base 7 --classifier-stride 256
```
