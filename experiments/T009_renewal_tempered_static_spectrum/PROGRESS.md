# T009 renewal-tempered static-spectrum theory/reanalysis

TASK: Test the frozen one-amplitude mode-resolved renewal tempering law against a scalar exponential-filter null using existing provenance-complete data only.

STATUS: BLOCKED

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Reconstructed the task-specific scientific constraint: T007/T008 event-level interventions remain closed and are excluded.
- Identified the requested calibration (`p=0.50, tau=100`) and holdout (`p=0.50, tau=200`) split.
- Committed the calibration/holdout protocol before executing any holdout comparison (`6eeb86279700259e471f5f6179c2ecbd1cebcb34`).
- Implemented and tested the exact finite discrete-time Green--Kubo reconstruction, mode-resolved survival factor, scalar-null construction, and input availability gate.
- Ran the availability gate: all seven frozen inputs are absent, so no calibration or holdout comparison was performed.

CURRENT MILESTONE: Complete data-availability assessment; the frozen holdout is unavailable.

CURRENT NUMERICAL RESULT: INELIGIBLE (not evaluated). The repository has T002 run-resolved velocity/MSD data only at p=0.38; T008 has p=0.50 H=64 endpoint pairs only. Neither meets the frozen spectrum/calibration/holdout contract.

BLOCKERS: Missing frozen input set: p=0.50 static spectrum; p=0.50 tau=100 run-resolved velocity/MSD; p=0.50 tau=200 run-resolved velocity/MSD/diffusion; input SHA-256 provenance.

NEXT STEP: Do not generate data or substitute observables. Only externally supplied, existing provenance-complete inputs satisfying PREREGISTRATION.md can reopen the frozen comparison.

GIT BRANCH: agent/physics-research-codex/06cacfe59e29

LATEST COMMIT: pending T009 preflight report commit
