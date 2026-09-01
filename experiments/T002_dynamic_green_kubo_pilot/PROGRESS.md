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
- Audited pre-specified parity-aware static Green--Kubo estimators at T=256 with independent-run SEMs.  The unweighted two-step zero-frequency cutoff is not accepted (z=2.59 against its zero-asymptote diagnostic); one-step and two-step Fejer/Cesaro sums each pass against direct exact-static MSD(256)/(4*256) with paired z=0.710.

CURRENT MILESTONE: Independent review of the T002 packet with the static regularization control attached.

CURRENT NUMERICAL RESULT: At lag 256, direct/GK MSD agreement is within 0.067 outer-run SEM for all conditions. D_GK versus D_MSD agrees for dynamic tau=100 (paired z=0.418) and fast tau=10 (z=0.623).  The raw static cutoff is rejected because of bipartite parity, but the pre-specified Fejer/Cesaro finite-time GK reconstruction passes the exact-static direct MSD endpoint with paired z=0.710 (eight independent runs). Static C(1)=-0.3841 +/- 0.0177; dynamic tau=100 C(1)=-0.3915 +/- 0.00362.

BLOCKERS: Overall T002 still awaits independent scientific review of the chosen finite-time convention; no structural-memory work is authorized.

NEXT STEP: Obtain independent judgment on the Fejer/Cesaro static control and whether the T002 dynamic comparison can advance; do not start structural-memory analysis.

GIT BRANCH: agent/physics-research-codex/7eebb5f6bf17

LATEST COMMIT: 4b88b897999f2f8c3e7f969ca0f06addc48ea467 (static-regularization audit)
