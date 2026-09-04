# T025 progress

TASK: T025_event_rate_weighted_green_kubo_accounting
STATUS: RUNNING
LAST UPDATE: 2026-09-04
COMPLETED MILESTONES: Stage-A protocol/schema/provenance audit; outcome-independent partition, no-fit event-rate-weighted estimator, residual treatment, overlap rule, future ID split, outer-run bootstrap, and PASS/FAIL/INCONCLUSIVE rules frozen. Independent review authorised the minimal raw-only prospective packet. The unmodified passive T023 recorder and legacy/output-invariance suite passed (11/11) before collection.
CURRENT MILESTONE: Collect and byte-hash/provenance-lock the frozen prospective raw packet without decoding trajectory values.
CURRENT NUMERICAL RESULT: None. No simulation, raw extraction, velocity decoding, correlation, Green--Kubo, direct-MSD, or response calculation was performed.
BLOCKERS: Existing T023 carries required event labels but is response-opened; T024 has disjoint IDs but lacks the pre-renewal/attempt fields. No existing packet is a valid new T025 holdout. No analysis access is authorised after raw collection.
NEXT STEP: Commit and push the raw-only collector and passed recorder-invariance validation, then run the one-time frozen collection and commit only the archive, provenance, and progress record.
GIT BRANCH: agent/physics-research-codex/6134c53ddfd2
LATEST COMMIT: ee8a1c0 (reviewed T023/T024/T025 frozen baseline integration)
