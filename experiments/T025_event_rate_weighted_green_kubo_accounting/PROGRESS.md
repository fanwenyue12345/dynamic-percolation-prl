# T025 progress

TASK: T025_event_rate_weighted_green_kubo_accounting
STATUS: REVIEW
LAST UPDATE: 2026-09-04
COMPLETED MILESTONES: Stage-A protocol/schema/provenance audit; outcome-independent partition, no-fit event-rate-weighted estimator, residual treatment, overlap rule, future ID split, outer-run bootstrap, and PASS/FAIL/INCONCLUSIVE rules frozen. Independent review authorised the minimal raw-only prospective packet. The unmodified passive T023 recorder and legacy/output-invariance suite passed (11/11) before collection. The frozen prospective packet was collected: 36 records (24 dynamic event-plus-velocity; 12 static velocity-only), 132 raw files, and a 6,548,498-byte archive with SHA-256 `0f8912f22e727710b2988b55c662d11de963e32cc7a31608d0ee27d50f517017`.
CURRENT MILESTONE: Independent review of the hash/provenance-locked raw packet.
CURRENT NUMERICAL RESULT: None. This milestone performed no velocity decoding, response reduction, prediction, Green--Kubo/direct-MSD calculation, or held-out transport access.
BLOCKERS: Analysis access remains unauthorised. Existing T023 is response-opened and T024 lacks the required event fields, so neither is a substitute for this new packet.
NEXT STEP: Preserve the archive and provenance unchanged; await explicit authorization for the preregistered staged analysis order.
GIT BRANCH: agent/physics-research-codex/6134c53ddfd2
LATEST COMMIT: 81366f8b3c8a12e332d34158ec4e760f5927dc99 (raw collector source used for collection)
