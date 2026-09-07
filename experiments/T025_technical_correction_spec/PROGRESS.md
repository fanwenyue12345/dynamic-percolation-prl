# T025 technical-correction specification progress

TASK: T025_technical_correction_spec
STATUS: REVIEW
LAST UPDATE: 2026-09-07
COMPLETED MILESTONES: Rebuilt this correction-specification branch on the reviewed T025 planning/evidence commit `71b68b9e50e02847a0ce08428d2b6043f066ac5d`, preserving its original T023--T025 artifacts and planning state. Transplanted only this separately versioned, non-executing correction-specification directory. The scope freezes the original packet, event definition, matching, predictor, horizon, IDs, and physical hypothesis. It specifies nested development/held-out/static resampling, retains the original invalid-draw and <1600-valid-draw INCONCLUSIVE rules, and defines the exact finite-record displacement-square identity. Test-first synthetic pre-execution checks cover the two new protocol clauses plus the previous seven synthetic cases.
CURRENT MILESTONE: Independent reviewer approval of the frozen correction specification; no correction-specific packet reducer exists or may run before that approval.
CURRENT NUMERICAL RESULT: Synthetic checks pass 8/8 on the rebuilt reviewed base. No T025 raw or derived artifact has been opened by this harness, reduced, modified, or reclassified in this task.
BLOCKERS: Reviewer approval is required before a correction-specific packet reducer or any corrected analysis may execute.
NEXT STEP: Reviewer checks this specification, including the nested draw contract and finite-record weights; only an explicit subsequent authorization may start implementation against the existing packet.
GIT BRANCH: agent/physics-research-codex/5201618fb880
LATEST COMMIT: pending corrected-base commit
