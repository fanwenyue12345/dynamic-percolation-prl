# T003 Structural-Memory Discrimination Pilot Progress

TASK: T003 — preregister independent structural-memory discrimination pilot

STATUS: RUNNING

LAST UPDATE: 2026-09-01

COMPLETED MILESTONES:

- Checked out the specified baseline commit `6b4c7e050b01d8db95494e5811b66d2ad87b8414` and audited T002 as a finite-time Green--Kubo/MSD control only.
- Preregistered the fixed-probe transition-kernel structural observable, cross-run renewal-matched null, 512-lag parity-resolved return statistic, run-ID bootstrap, and three-condition ordering acceptance rule before generating any T003 trajectory.
- Added an overwrite-protected raw recorder, an all-origin C++ reducer, and Python aggregation that recomputes the all-distinct-run null under each run-ID bootstrap weighting.  Unit tests cover the fixed kernel, null normalization, parity separation, persistence rule, and right-censoring.
- Generated and checksum-recorded 24 raw trajectories (three renewal times times eight independent run IDs), then retained only provenance hashes and processed curves/tables under version control.
- Completed the frozen 2,000-resample analysis.  The observed structural decay times are 9, 42, and 82 for tau=10, 50, and 100.  The even return times are 8, 24, 38; odd return times are 5, 11, 15.  All three strict orderings hold in 1.000 of retained bootstrap resamples.

CURRENT MILESTONE: Independent-review handoff complete; awaiting scientific review of the narrow Gate-2 result.

CURRENT NUMERICAL RESULT: The preregistered finite-horizon ordering criterion passes: t_struct=(9,42,82), t_ret_even=(8,24,38), and t_ret_odd=(5,11,15) for tau=(10,50,100), with all-ordering run-ID bootstrap fraction 1.000.  This is a narrow local-memory ordering result only.

BLOCKERS: None for review.  Generality beyond the selected p, finite M, probe grid, and horizon is not tested.

NEXT STEP: Independent scientific review; do not promote this pilot to an escape, topology-change, or asymptotic-diffusion claim.

GIT BRANCH: agent/physics-research-codex/29017cb9eaee

LATEST COMMIT: d5de2c521950ebb35c4d7c9d62d867cb7282cb72 (T003 runner, reduction, processed result, and review packet)
