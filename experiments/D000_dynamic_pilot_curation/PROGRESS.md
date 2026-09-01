# D000 progress

TASK: Curate minimal dynamic-percolation pilot dataset for T002

STATUS: RUNNING

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- Read-only source inventory completed.
- Confirmed the absence of trajectory- and bond-history-level records in the source data.
- Identified six compact `M=200, p=0.380` aggregate-MSD conditions for curation.

CURRENT MILESTONE: Copy selected files, generate checksum manifest, and verify byte identity.

CURRENT NUMERICAL RESULT: Selected aggregate data total is expected to be below 1 MB; it cannot support the planned T002 Green–Kubo reconstruction without new trajectory output.

BLOCKERS: None for curation. T002 trajectory-level analysis will require separately generated or recovered raw trajectory data.

NEXT STEP: Complete copy and checksum verification; document the limitations in the pilot README.

GIT BRANCH: `agent/physics-research-codex/WENY-6-curate-pilot`

LATEST COMMIT: `c72ac4b0e9c7a3cfc2499589c7e763e7b824bd12` (baseline)
