# T008 effect-blind local-event availability

## Scope

This scout contains no paired actual/no-op branch, displacement, endpoint, or trajectory record. It evolves the production renewal/walker process only to count selected bond-update attempts incident on the deterministic target walker and classify their immediate one-step move-set change.

## Frozen configuration

The 32 records use `M=200`, `p=0.50`, `gamma=1`, 64 walkers, run IDs 1–16, 4,000 burn-in steps, and 4,000 counted search steps at each `tau_bond=100,200`. The complete command is preserved in `run_effect_blind_scout.py`; every output names the seed, condition, run ID, and counts only.

## Availability result

The preregistered all-run-ID feasibility rule passes.

| tau_bond | runs with gain/loss/neutral | gain count range | loss count range | neutral count range |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 16/16 | 19–42 | 35–60 | 64–97 |
| 200 | 16/16 | 11–26 | 16–35 | 30–47 |

Every run has at least one event of every requested label. These counts justify event availability only; they are not transport outcomes and do not test the T008 physical hypothesis.

## Outcome boundary

No production paired trial, displacement reducer, bootstrap result, or outcome table is present. The only next permissible action is independent review of the frozen protocol. If later authorized, the predeclared branch design and PASS/FAIL rule in `README.md` and `config.json` must be used unchanged.
