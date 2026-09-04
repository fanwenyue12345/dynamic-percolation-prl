# T025 progress

TASK: T025_event_rate_weighted_green_kubo_accounting
STATUS: REVIEW
LAST UPDATE: 2026-09-04
COMPLETED MILESTONES: Stage-A protocol/schema/provenance audit; outcome-independent partition, no-fit event-rate-weighted estimator, residual treatment, overlap rule, future ID split, outer-run bootstrap, and PASS/FAIL/INCONCLUSIVE rules frozen. Independent review authorised the minimal raw-only prospective packet. The unmodified passive T023 recorder and legacy/output-invariance suite passed (11/11) before collection. The frozen prospective packet was collected: 36 records (24 dynamic event-plus-velocity; 12 static velocity-only), 132 raw files, and a 6,548,498-byte archive with SHA-256 `0f8912f22e727710b2988b55c662d11de963e32cc7a31608d0ee27d50f517017`. Independent review accepted the development response: all 16 masks are supported in both occupancies. The authorised structural stage hash-verified that frozen artifact, then opened only held-out event records/metadata for IDs 307--312. It hash-locked every run's exhaustive origin-class counts, `pi[r,m]`, and sole `P[r]` before any velocity or transport-response access.
CURRENT MILESTONE: Independent review of the held-out structural prediction artifact before any held-out/static velocity access.
CURRENT NUMERICAL RESULT: All 12 held-out runs have valid exhaustive class partitions with `X=0`, `N=0`, and `E_unmatched=0`; all changed origins are exact-pre-mask matched (`q_event=1`). `results/HELDOUT_STRUCTURAL_PREDICTIONS.json` holds the frozen 12 run-level `P[r]` values and `pi[r,m]`; its SHA-256 is recorded in `results/HELDOUT_STRUCTURAL_PREDICTIONS_PROVENANCE.json`. No held-out/static velocity payload, transport target, Green--Kubo/MSD score, bootstrap, or decision statistic has been accessed.
BLOCKERS: Held-out/static velocities and all transport-response calculations remain unauthorised until independent review accepts the hash-locked structural prediction artifact.
NEXT STEP: Preserve development and structural artifacts unchanged and await explicit authorization for the response phase.
GIT BRANCH: agent/physics-research-codex/071c74089065
LATEST COMMIT: 56426653c1c695cd850a8503cdca285eb449c61e (held-out structural artifact lock)
