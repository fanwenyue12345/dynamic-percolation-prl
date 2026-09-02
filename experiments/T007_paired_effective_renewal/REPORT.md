# T007 Stage A result

## Scientific question

Do walker-centred topology-changing renewal events have a reproducible paired finite-horizon transport effect that is absent for neutral renewal events?

## Frozen method and parameters

The effect-blind scout fixed the production matrix to `M=200`, `gamma=1`, `p=0.50`, and `tau_bond=100,200`. At each condition, 16 independent run IDs were used for each gain, loss, and neutral class (96 paired trials total). Each trial cloned the complete post-random-draw state at the selected event; the actual arm applied the selected state-dependent bond flip and the counterfactual arm restored only that bond. Both arms used the same future random schedule for 64 MC steps. The primary outcome was the target walker's squared unwrapped displacement relative to its pre-event position.

## Main numerical result

For both `tau_bond=100` and `200`, all 16 gain, 16 loss, and 16 neutral paired differences were exactly zero. Consequently, the topology-aligned primary contrast `T=(mean(Delta_gain)-mean(Delta_loss))/2` was `0.0`, its 95% run-ID bootstrap interval was `[0.0, 0.0]`, and `P_bootstrap(T>0)=0.0`. The event-label-shuffle 95th percentile was also `0.0`; the strict requirement that the observed contrast exceed it therefore fails. Neutral controls meet the practical-null criterion, but that cannot compensate for the absent topology-changing response.

## Decision and interpretation

**Stage A: FAIL. Stage B: prohibited.** Under the frozen event definition, horizon, and production matrix, a topology-changing selected-bond update did not yield a detectable causal change in the target walker's finite-horizon displacement beyond the common renewal stream. This does not prove that no longer-horizon or differently scoped causal effect exists; the T007 stopping rule explicitly forbids replacing the event definition or outcome after this failure. The present walker-centred structural-memory/escape mechanism route therefore stops at the required human decision gate.

## Required nulls

- Paired neutral events: mean and 95% run-ID interval both `0.0`.
- Event-label shuffle: no within-`tau_bond` class contrast, with 95th percentile `0.0`.
- Raw update-count / `tau_bond` null: it carries no within-condition event label; the observed label contrast is zero at both rates, so it supplies no predictive information beyond the common renewal clock.

## Reproduction

```bash
python3 -m unittest discover -s experiments/T007_paired_effective_renewal/tests -p 'test_*.py' -v
python3 experiments/T007_paired_effective_renewal/run_stage_a.py
python3 experiments/T007_paired_effective_renewal/analyze_stage_a.py
```

Raw trial directories are ignored and overwrite-protected. Versioned `data/processed/trials.json`, `data/processed/provenance.json`, and `tables/` provide the analysed records, configuration, checksums, and final decision.
