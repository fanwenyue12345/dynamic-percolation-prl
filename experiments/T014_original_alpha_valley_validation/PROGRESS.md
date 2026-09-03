# T014 progress

TASK: T014_original_alpha_valley_validation

STATUS: COMPLETED

LAST UPDATE: 2026-09-03

COMPLETED MILESTONES:

- Located the historical manuscript estimator and sealed its SHA-256.
- Sealed provenance-distinct historical discovery MSD/alpha curves.
- Froze all six interval endpoints, bootstrap seed, count, summaries, and decision rule before T011 numerical data access.
- Proved direct-call, bitwise equality to the historical estimator on a fixed synthetic MSD curve.
- Executed the 10,000-resample complete-run bootstrap and wrote the sealed output tables and figure.

CURRENT MILESTONE: Completed; ready for independent reviewer verification.

CURRENT NUMERICAL RESULT: Overall FAIL.  tau=1000 has simultaneous lower bounds (-0.09185, 0.38075) for (Delta_down, Delta_up); tau=10000 has (-0.03545, 0.50966).

BLOCKERS: None.

NEXT STEP: Return to the required human decision gate; do not tune intervals, alpha settings, or mechanism claims.

GIT BRANCH: agent/physics-research-codex/3ff160effe28

LATEST COMMIT: 57b51c431f291608ba52604ccfa0421eaeb8fc82 (frozen confirmation outputs)
