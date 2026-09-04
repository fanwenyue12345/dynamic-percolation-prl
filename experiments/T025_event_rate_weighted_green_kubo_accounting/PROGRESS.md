# T025 progress

TASK: T025_event_rate_weighted_green_kubo_accounting
STATUS: REVIEW
LAST UPDATE: 2026-09-04
COMPLETED MILESTONES: Stage-A protocol/schema/provenance audit; outcome-independent partition, no-fit event-rate-weighted estimator, residual treatment, overlap rule, future ID split, outer-run bootstrap, and PASS/FAIL/INCONCLUSIVE rules frozen. Independent review authorised the minimal raw-only prospective packet. The unmodified passive T023 recorder and legacy/output-invariance suite passed (11/11) before collection. The frozen prospective packet was collected: 36 records (24 dynamic event-plus-velocity; 12 static velocity-only), 132 raw files, and a 6,548,498-byte archive with SHA-256 `0f8912f22e727710b2988b55c662d11de963e32cc7a31608d0ee27d50f517017`. Independent review accepted it as raw evidence only. The archive SHA-256 was reverified, then exactly the 12 dynamic-development records were opened and their condition-specific response artifact/provenance were hash-locked.
CURRENT MILESTONE: Independent review of the frozen development-response artifact before any held-out structural access.
CURRENT NUMERICAL RESULT: For both occupancies, `S_dev` contains masks 0--15, each supported by all six development runs. Condition-specific equal-run `delta_m` values and run-level contrasts are frozen in `results/DEVELOPMENT_RESPONSE.json`; its SHA-256 is recorded in `results/DEVELOPMENT_RESPONSE_PROVENANCE.json`. No held-out record, static-reference velocity, final transport target, or prediction has been accessed.
BLOCKERS: Held-out structural/velocity records and static-reference velocities remain unauthorised until independent review of this hash-locked development artifact.
NEXT STEP: Preserve the artifact/provenance unchanged and await explicit authorization for the held-out structural-only event-rate phase.
GIT BRANCH: agent/physics-research-codex/6134c53ddfd2
LATEST COMMIT: 306bbb8 (development-only reducer contract; result/provenance commit pending)
