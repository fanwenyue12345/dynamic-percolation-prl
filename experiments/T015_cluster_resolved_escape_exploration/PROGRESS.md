# T015 progress

TASK: T015_cluster_resolved_escape_exploration

STATUS: COMPLETED

LAST UPDATE: 2026-09-03

COMPLETED MILESTONES:

- Sealed existing T010 and T001 inputs, bins, statistics, and prohibitions.
- Produced censored Kaplan--Meier survival/hazard and restricted-mean tables for every tau/bin combination.
- Produced walker-local displacement and resolvable lag-32 correlation factors, plus no-extrapolation static clocks and Lambda where supported.
- Corrected aggregation so frozen equal-run, walker-local `m2` is retained for every nonempty tau/bin independently of lag-32 eligibility; added run-component counts and a regression test for unresolved correlation.

CURRENT MILESTONE: Correction complete; ready for independent review.

CURRENT NUMERICAL RESULT: Existing-data packet written.  All nonempty tau/bin rows now report `m2` and its contributing run count; `g_corr` remains NA where fixed lag-32 coverage fails.  Static Lambda is supported only through bin [32,63]; no large-bin extrapolation was performed.

BLOCKERS: T010 does not preserve reference-cluster topology.  Static exploration is therefore a no-extrapolation T001 spectral-bin lookup, not a new topology reconstruction.

NEXT STEP: Reviewer decides whether the supported conditioned evidence warrants a bounded next theory question; do not scan tau or fit laws automatically.

GIT BRANCH: agent/physics-research-codex/44691a1a3c5c

LATEST COMMIT: Pending correction commit (T015 m2/correlation decoupling)
