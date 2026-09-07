# T026 ordered-event interaction accounting

## Scientific question

At the fixed Section J conditions, can the robust positive T025-C signed-return residual be reduced by the non-additive interaction of two ordered, same-walker changed-mask events with overlapping length-256 return windows?

## Scope

This is the sole authorised Section J study: one disjoint 18-record packet at `p=0.45`, `M=100`, `gamma=1`, `tau_bond=50`, `H=256`, 64 walkers, 512 burn-in steps, and 1,024 recorded steps. It comprises six dynamic-development, six dynamic-confirmation, and six static-reference records. It introduces no new physical parameter, fitted coefficient, event type, occupancy, or raw-data overwrite.

## Pre-production accounting contract

For an eligible window origin `(walker, t)` and separation `1 <= s < H`, an ordered pair is the unique tuple `(walker, t, s)`, with `t` a valid return-budget origin and `t+s` inside its return window. Each tuple is counted once. The pair exposure is the number of supported changed/changed tuples divided by the number of eligible `(walker, t)` origins. This is the density of pair interactions per budget origin; it does not divide by `H` because each valid separation is a distinct ordered interaction.

For each exact pair pre-mask stratum `(m_i, m_j)`, the development interaction is

`I = B(E,E) - B(E,U) - B(U,E) + B(U,U)`,

where `E` is a changed mask event, `U` is an attempted-but-unchanged control, and `B` is the signed return budget from the first event's length-`H` window. The alternating contrast annihilates every additive one-event contribution. Therefore the confirmation prediction is explicitly incremental,

`P_pair = P_imm + rho_pair * I_dev`,

with a fixed unit coefficient. `P_imm` is retained exactly once; no marginal event rate or one-event contrast is inserted into the pair term.

The timestamp control permutes changed-event timestamps within each `(run, walker, pre-mask)` stratum using a fixed recorded permutation. It preserves changed-event count, walker identity, and pre-mask composition but changes same-walker ordered-pair exposure. It is event-only and is fixed before confirmation/static velocity access.

## Gates and outcomes

Before confirmation velocities may be opened, synthetic tests must establish: unique tuple counting/normalization; additive cancellation and no duplicate `P_imm`; exact four-cell strata and timestamp-control invariance properties; distinct development/confirmation/static run samples with run-level bootstrap uncertainty; and explicit PASS/FAIL/INCONCLUSIVE rules.

Development support requires all four cells in a stratum for at least four of six development records. A failed support audit, fewer than 1,600 valid draws, a provenance mismatch, or a matched-window reconstruction error is **INCONCLUSIVE** and stops the study.

**PASS** requires: independent confirmation immediate residual positive with `z >= 5`; pair residual `z <= 2`; 95% lower bound of explained immediate residual at least `0.50`; and timestamp control below `0.50` on the same lower-bound score. **FAIL** requires all technical gates, immediate residual `z >= 5`, and a 95% upper bound on explained residual no greater than zero. All other technically valid outcomes are **INCONCLUSIVE**. Either FAIL or INCONCLUSIVE stops automatic expansion.

## Reproduction

The current stage is synthetic only. Run:

```bash
python3 -m unittest discover -s experiments/T026_ordered_event_interaction_accounting/tests -v
```

Reproduce the completed packet reduction with:

```bash
python3 experiments/T026_ordered_event_interaction_accounting/run_t026_study.py --execute-authorized-t026-reduction
python3 experiments/T026_ordered_event_interaction_accounting/correct_t026_bootstrap.py --execute-authorized-t026-bootstrap-correction
```

The scripts refuse to overwrite existing output. `FINAL_RESPONSE.json` is retained as an audit artifact but does not propagate development uncertainty. The authoritative result is `results/FINAL_RESPONSE_BOOTSTRAP_CORRECTED.json`.

## Limitations

This pair-truncated functional tests a bounded non-additive accounting contribution. A PASS would not prove unique causality, an all-parameter closure, the full MSD curve, or `D_infty`.
