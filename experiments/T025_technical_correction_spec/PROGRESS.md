# T025 technical-correction specification progress

TASK: T025_technical_correction_spec
STATUS: REVIEW
LAST UPDATE: 2026-09-07
COMPLETED MILESTONES: Created a separately versioned, non-executing technical-correction specification. The scope freezes the original packet, event definition, matching, predictor, horizon, IDs, and physical hypothesis. It specifies nested development/held-out/static resampling and the exact finite-record displacement-square identity. Test-first synthetic pre-execution checks passed 7/7: three independently specified small finite records validate direct displacement squares against matched-window reconstruction, one demonstrates the inequivalence of record-wide stationary lag averaging, and two checks verify three-population draw isolation plus development uncertainty propagation into P.
CURRENT MILESTONE: Independent reviewer approval of the frozen correction specification; no correction-specific packet reducer exists or may run before that approval.
CURRENT NUMERICAL RESULT: Synthetic checks pass 7/7. No T025 raw or derived artifact has been opened by this harness, reduced, modified, or reclassified in this task.
BLOCKERS: Reviewer approval is required before a correction-specific packet reducer or any corrected analysis may execute.
NEXT STEP: Reviewer checks this specification, including the nested draw contract and finite-record weights; only an explicit subsequent authorization may start implementation against the existing packet.
GIT BRANCH: agent/physics-research-codex/cdddb4463937
LATEST COMMIT: 297e285c2fed5cd23784d62fbf67aace7c644731 (synthetic pre-execution tests)
