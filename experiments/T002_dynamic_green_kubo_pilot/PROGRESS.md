# T002 Dynamic Green--Kubo Pilot Progress

TASK: T002 Dynamic Green--Kubo and return-correlation pilot

STATUS: COMPLETED

LAST UPDATE: 2026-09-01

COMPLETED MILESTONES:

- Defined an eight-independent-run pilot matrix with exact static, dynamic, and fast-renewal controls.
- Defined immutable compile-time source identification and per-trajectory SHA256 provenance requirements.
- Verified the synthetic alternating-step direct-MSD / discrete Green--Kubo identity and compiled the production analyzer.
- Generated 24 immutable-source trajectories: 3 conditions times 8 independent run IDs.
- Verified every production metadata source ID and SHA256, and verified zero bond-update attempts in all exact-static controls.
- Aggregated C(lag), direct stationary MSD, Green--Kubo MSD, and diffusion estimates using run IDs as the only outer replicates.
- Audited pre-specified parity-aware static Green--Kubo estimators at T=256 with independent-run SEMs.  The unweighted two-step zero-frequency cutoff is not accepted (z=2.59 against its zero-asymptote diagnostic); one-step and two-step Fejer/Cesaro sums each pass against direct exact-static MSD(256)/(4*256) with paired z=0.710.
- Applied the editor-directed reporting correction without new trajectories: D_F(256) paired with MSD_direct(256)/(4*256) is now the sole common finite-time comparison across frozen-network, tau=100, and tau=10 conditions. Raw cutoff and 128--256 slope values are diagnostics only.
- Independently passed the corrected finite-time Fejer/endpoint packet and integrated its scoped T002 result into main. No asymptotic-diffusion or structural-memory claim was accepted.

CURRENT MILESTONE: Scoped finite-time T002 PASS integrated; Gate 2 remains a separate, not-yet-started structural-memory discrimination task.

CURRENT NUMERICAL RESULT: The common finite-time Fejer reconstruction D_F(256) agrees with the matching direct MSD endpoint across the eight independent runs: frozen-network control paired z=0.710, dynamic tau=100 z=0.350, and fast tau=10 z=0.592. The raw cutoff and 128--256 MSD slope are diagnostics, not common finite-time transport estimates. D_F(256) is not D_\infty and does not establish either a nonzero static diffusion constant or an asymptotic dynamic diffusion coefficient. Static C(1)=-0.3841 +/- 0.0177; dynamic tau=100 C(1)=-0.3915 +/- 0.00362.

BLOCKERS: None for the scoped finite-time T002 result. Asymptotic diffusion and structural-memory claims remain outside this completed task.

NEXT STEP: Define a separate Gate-2 structural-memory discrimination protocol with a pre-registered observable, renewal-matched null, independent-run uncertainty, and acceptance criterion.

GIT BRANCH: main

LATEST COMMIT: 86c7e4e91fa1197c05a07c79671638917b50ee50 (independently passed corrected T002 branch)
