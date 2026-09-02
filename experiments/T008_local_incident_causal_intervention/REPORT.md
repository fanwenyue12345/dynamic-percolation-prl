# T008 local incident-bond causal intervention — outcome report

## Scientific question and hypothesis

For a renewal update incident on the current target-walker site, does an immediate one-step-kernel gain causally increase its finite-horizon squared displacement relative to an exact selected-bond no-op, while a loss decreases it? The preregistered hypothesis required a positive gain response, a negative loss response, and a local-neutral no-op response within the equivalence interval.

## Frozen method and parameters

The run used the committed local definition only: gain is an incident closed-to-open selected update, loss an incident open-to-closed selected update, and neutral an incident redraw that leaves the bond unchanged. Each event clones the complete post-draw state; the actual arm applies only the selected update and the no-op arm restores only that bond. Both arms consume the same fixed future renewal and per-walker random-number schedule.

Parameters were `M=200`, `p=0.50`, `gamma=1`, `tau_bond=100,200`, 64 walkers, run IDs 1–16, 4,000 burn-in/search steps, and `H=64`. The endpoint is target-walker squared unwrapped displacement from the event position, `Delta=D_actual-D_noop`.

## Exact reproduction commands

```bash
python3 -m unittest discover -s experiments/T008_local_incident_causal_intervention/tests -p 'test_*.py' -v
python3 experiments/T008_local_incident_causal_intervention/run_outcomes.py
```

The runner does not overwrite the 96 raw records. It recomputes the deterministic processed records and output tables from the preserved raw files.

## Outputs

- `data/raw/tau{100,200}/{gain,loss,neutral}/runXX/trial.json`: 96 immutable paired records.
- `data/processed/paired_records.json`: raw records collected with SHA-256 provenance.
- `tables/preregistered_outcome.json` and `tables/condition_summary.csv`: frozen run-ID bootstrap and label-shuffle decision.
- `tables/tau_raw_update_null.json`: the tau/raw-update control with local labels removed.

## Main numerical result

The preregistered two-condition decision is **FAIL**.

| tau_bond | gain mean (95% CI) | loss mean (95% CI) | neutral 95% CI | result |
| --- | --- | --- | --- | --- |
| 100 | -4.750 ([-10.750, -0.500]) | 1.375 ([-8.562, 11.250]) | [0, 0] | FAIL |
| 200 | -6.312 ([-14.500, 1.250]) | 5.500 ([0.250, 12.875]) | [0, 0] | FAIL |

At tau=100, `P_bootstrap(gain>0)=0.0000` and `P_bootstrap(loss<0)=0.3868`; at tau=200 these are `0.0510` and `0.0076`. Both gain and loss also fail their preregistered within-tau label-shuffle thresholds. The neutral control is exactly null in every recorded pair.

## Interpretation and limitations

The frozen local causal-effect criterion is not supported in this single production regime. Under the preregistered stopping rule, this FAIL terminates the effective-renewal causal-mechanism route; it neither establishes an effective-renewal mechanism nor explains the alpha-valley. It is not evidence about untested horizons, parameters, or alternative observables, all of which are outside the authorized route and were not changed.
