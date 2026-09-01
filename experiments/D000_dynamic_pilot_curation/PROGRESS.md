# D000 progress

TASK: Curate minimal dynamic-percolation pilot dataset for T002

STATUS: COMPLETED

LAST UPDATE: 2026-09-01 Asia/Shanghai

COMPLETED MILESTONES:

- Read-only source inventory completed.
- Confirmed the absence of trajectory- and bond-history-level records in the source data.
- Identified six compact `M=200, p=0.380` aggregate-MSD conditions for curation.
- Copied 12 unmodified source tables (six ensemble-MSD plus six alpha companions).
- Created a 12-row SHA256 manifest and verified both source and copy for every row.

CURRENT MILESTONE: Curation complete; awaiting scientific review before T002 work begins.

CURRENT NUMERICAL RESULT: Selected data total is 844419 bytes; all 24 source/copy SHA256 checks passed. The data cannot support the planned T002 Green–Kubo reconstruction without new trajectory output.

BLOCKERS: None for curation. T002 trajectory-level analysis requires separately generated or recovered raw trajectory data.

NEXT STEP: Obtain walker-resolved, unwrapped-coordinate trajectories (and bond-update records if structural memory is in scope) before executing T002.

GIT BRANCH: `agent/physics-research-codex/WENY-6-curate-pilot`

LATEST COMMIT: `b18ef7a` (inventory milestone; final curation commit follows this update)
