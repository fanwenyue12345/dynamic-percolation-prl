# T002 Dynamic Green--Kubo Pilot Progress

TASK: T002 Dynamic Green--Kubo and return-correlation pilot

STATUS: REVIEW

LAST UPDATE: 2026-09-01

COMPLETED MILESTONES:

- Defined an eight-independent-run pilot matrix with exact static, dynamic, and fast-renewal controls.
- Defined immutable compile-time source identification and per-trajectory SHA256 provenance requirements.
- Verified the synthetic alternating-step direct-MSD / discrete Green--Kubo identity and compiled the production analyzer.
- Generated 24 immutable-source trajectories: 3 conditions times 8 independent run IDs.
- Verified every production metadata source ID and SHA256, and verified zero bond-update attempts in all exact-static controls.
- Aggregated C(lag), direct stationary MSD, Green--Kubo MSD, and diffusion estimates using run IDs as the only outer replicates.

CURRENT MILESTONE: Independent review of the T002 pilot packet.

CURRENT NUMERICAL RESULT: At lag 256, direct/GK MSD agreement is within 0.067 outer-run SEM for all conditions. D_GK versus D_MSD agrees for dynamic tau=100 (paired z=0.418) and fast tau=10 (z=0.623), but not static (z=10.29) because the exact static walk has persistent bipartite parity correlations. Static C(1)=-0.3841 +/- 0.0177; dynamic tau=100 C(1)=-0.3915 +/- 0.00362.

BLOCKERS: None.

NEXT STEP: Obtain independent judgment on the static Green--Kubo regularization required by the exact bipartite static control; do not start structural-memory analysis.

GIT BRANCH: agent/physics-research-codex/a52382419b71

LATEST COMMIT: b119684905ff497460881cca964a90167dbcfa82
