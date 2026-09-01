# T003 Structural-Memory Discrimination Pilot Progress

TASK: T003 — preregister independent structural-memory discrimination pilot

STATUS: RUNNING

LAST UPDATE: 2026-09-01

COMPLETED MILESTONES:

- Checked out the specified baseline commit `6b4c7e050b01d8db95494e5811b66d2ad87b8414` and audited T002 as a finite-time Green--Kubo/MSD control only.
- Preregistered the fixed-probe transition-kernel structural observable, cross-run renewal-matched null, 512-lag parity-resolved return statistic, run-ID bootstrap, and three-condition ordering acceptance rule before generating any T003 trajectory.

CURRENT MILESTONE: Commit and push preregistration; then implement and test the minimal auditable runner and analysis.

CURRENT NUMERICAL RESULT: No T003 trajectories have been generated.  No structural-memory, escape, or long-time-diffusion claim is made.

BLOCKERS: None.  The fixed protocol projects below six CPU hours and below 10 GB.

NEXT STEP: Add failing unit tests for the kernel, cross-run null, parity envelopes, and censored decay-time rules.

GIT BRANCH: agent/physics-research-codex/29017cb9eaee

LATEST COMMIT: 6b4c7e050b01d8db95494e5811b66d2ad87b8414 (baseline)
