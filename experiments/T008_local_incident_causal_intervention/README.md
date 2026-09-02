# T008 local incident-bond causal intervention — frozen preregistration

## Purpose and boundary

T008 is the single authorized locality test following T007. It asks whether a selected renewal changes transport only when it changes the target walker's immediately available one-step moves. This directory contains an outcome-blind feasibility scout, protocol, tests, and provenance only. It must not contain a paired transport outcome or production trajectory until an independent review explicitly authorizes that phase.

## Fixed production regime

`M=200`, `p=0.50`, `gamma=1`, `tau_bond=100,200`, 64 walkers, 16 independent run IDs, 4,000 burn-in steps, 4,000 event-search steps, and endpoint horizon `H=64` are fixed. These are the T007 production settings. The target walker for a selected update at `(time, update_index)` is fixed before simulation as `(time*1315423911 + update_index) mod 64`.

## Local event definition

An update is eligible only if its selected stored bond is incident on the target walker's current site immediately before that selected update. Let `A_minus` and `A_plus` be the sets of open outgoing directions at that site, ordered East, West, South, North, immediately before and after applying the selected production update.

- **LOCAL GAIN:** `A_plus \ A_minus` is nonempty. With one selected bond this is exactly a closed-to-open incident update and raises the target degree by one.
- **LOCAL LOSS:** `A_minus \ A_plus` is nonempty. This is exactly an open-to-closed incident update and lowers the target degree by one.
- **LOCAL NEUTRAL:** the selected incident update consumes the production random variables but leaves that bond unchanged, hence `A_plus=A_minus`.

The event class uses no fitted threshold, no component geometry, and no future walker trajectory.

## Effect-blind feasibility gate

The scout runs the unbranched production process and records only selected incident-update counts and the three local labels. It never calculates a displacement, makes a branch, or writes a trajectory. For every tau and every run ID, at least one gain, loss, and neutral event must occur during the frozen 4,000-step search. Failure of this availability gate stops T008 before outcome generation and does not allow a parameter, horizon, or event-definition change.

## Frozen outcome design (review-authorized single run)

At the first qualifying event of a requested class, after consuming the selected edge index and update draw, clone bonds, all walkers' wrapped and unwrapped coordinates, target identity, batch position, and RNG state. The actual arm applies the selected production update; the counterfactual restores only that selected bond to its pre-event state. Both arms use the same fixed-per-walker future-random schedule, including unused draws for isolated walkers, remaining renewal updates, and all otherwise identical dynamics. The sole primary endpoint is `Delta=D_actual(H=64)-D_noop(H=64)`, where `D` is the target walker's squared unwrapped displacement from its pre-event position. Run ID is the sole outer uncertainty unit.

## Nulls and two-condition PASS/FAIL rule

The preregistered controls are matched local neutral/no-op pairs, the T007 within-`tau_bond` event-label-shuffle null, and the tau/raw-update-count null with no within-condition local-label information. At each tau separately, gain mean Delta must have a strictly positive 95% run-ID-bootstrap interval and `P(Delta_gain>0)>=0.95`; loss mean Delta must have a strictly negative interval and `P(Delta_loss<0)>=0.95`; the neutral interval must be strictly inside `[-1,1]`; and gain/loss means must respectively exceed/fall below the shuffled 95th/5th percentile. **PASS** requires every condition at both tau values. Otherwise **FAIL**.

A null/FAIL terminates the effective-renewal causal-mechanism route. No change to `H`, endpoint, parameters, event definition, or replacement test follows. A PASS proceeds only to independent review and does not itself make a manuscript or PRL claim.

## Commands

```bash
python3 -m unittest discover -s experiments/T008_local_incident_causal_intervention/tests -p 'test_*.py' -v
python3 experiments/T008_local_incident_causal_intervention/run_effect_blind_scout.py
python3 experiments/T008_local_incident_causal_intervention/run_outcomes.py
```

The second command is the already-completed availability-only scout. The third command is the one reviewer-authorized outcome matrix and preserves 96 raw paired records before applying the frozen bootstrap and null controls.
