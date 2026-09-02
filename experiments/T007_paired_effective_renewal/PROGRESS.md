# T007 paired effective-renewal intervention

TASK: Establish or reject a walker-centred causal topology-renewal mechanism using a bounded, production-scale paired actual/no-op intervention.

STATUS: RUNNING

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Regression-tested exact periodic gain/loss/neutral classifier.
- Completed an effect-blind production-scale event-count scout at `p=0.38,0.50` and `tau_bond=100,200` without computing a branch or dynamical outcome.
- Selected `p=0.50`, `tau_bond=100,200` solely because both supply separate gain, loss, and neutral classes.
- Frozen the complete Stage A preregistration before generating paired outcome records: conditions, `H=64` primary displacement, event search, outer run-ID bootstrap, label-shuffle/tau-only nulls, neutral equivalence margin, and binary PASS/FAIL rule.
- Added regression tests for exact periodic event classification, effect-blind scout output, selected-edge-only arm difference, synchronized future RNG streams, and paired trial records.

CURRENT MILESTONE: Commit and push the frozen preregistration and tested branch runner, then generate the Stage A production records without changing the protocol.

CURRENT NUMERICAL RESULT: In the deterministic one-in-256 successful-flip classifier sample, `p=0.50` produced 283/261/2,594 gain/loss/neutral events at `tau_bond=100` and 141/140/1,276 at `tau_bond=200`.

BLOCKERS: None.

NEXT STEP: Generate the 96 frozen production paired trials, reduce only their recorded primary/secondary outcomes, and apply the preregistered analysis.

GIT BRANCH: agent/physics-research-codex/977797925488

LATEST COMMIT: 6b4c7e0
