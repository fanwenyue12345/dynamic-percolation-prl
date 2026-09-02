TASK: T010 frozen-inventory alpha-valley theory/reanalysis

STATUS: COMPLETED

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Froze the main-branch T002 inventory, one common master shape, global
  tm = b * tau_bond scaling, and run-ID bootstrap before holdout evaluation.
- Implemented and unit-tested the parity-resolved Green--Kubo reconstruction
  and frozen run-ID bootstrap protocol.
- Derived joint walker--bond Markov and projected-memory statements, exact
  discrete Green--Kubo identities, and the conditional alpha-valley theorem.
- Reanalysed all existing T002 run-resolved curves; no trajectories or
  interventions were generated.
- Completed the tau=10 training / tau=100 holdout test and literature audit.

CURRENT MILESTONE: Completed frozen-inventory reassessment.

CURRENT NUMERICAL RESULT: NO-GO.  Training gives tm = 2.2475 +/- 0.0011;
the frozen holdout prediction gives t-min = 77.19 +/- 0.33 and alpha-min =
0.3673 +/- 0.0012, while the observed holdout gives t-min = 8.909 +/- 0.039
and alpha-min = 0.56654 +/- 0.00009.  T002 has no validated D-infinity, so
the long-time criterion cannot pass.

BLOCKERS: The proposed master law is terminally unsupported on the frozen
inventory.  A condition-specific replacement function is prohibited.

NEXT STEP: Narrow any future account to exact identities and the explicitly
conditional theorem; do not claim a universal or causal renewal-cancellation
law from this route.

GIT BRANCH: agent/physics-research-codex/3d85af15bfcf

LATEST COMMIT: 229135ca9e27046b3ab84ca97dffba27321f38f9 (T010 result commit;
the next commit records this progress-field update)
