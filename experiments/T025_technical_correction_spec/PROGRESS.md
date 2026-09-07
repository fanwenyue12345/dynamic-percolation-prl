# T025 technical-correction specification progress

TASK: T025_technical_correction_spec
STATUS: REVIEW
LAST UPDATE: 2026-09-07
COMPLETED MILESTONES: Rebuilt this correction branch on reviewed commit `71b68b9e50e02847a0ce08428d2b6043f066ac5d`, preserving original T023--T025 artifacts and planning state. Implemented a separate refusal-gated reducer, verified the original raw/development/structural/final hashes before response access, and executed the authorized corrected reanalysis once. The reducer uses the frozen 2,000-draw development/held-out/static resampling and exact matched-window displacement-square reconstruction. Synthetic and reducer contracts pass 12/12; the unchanged original T025 test suite passes 17/17. A later bounded analytical check of the proposed history split found no active or completed equivalent check; it proves only that history splitting changes an aggregate prediction when both conditional responses and development-to-confirmation history mixture differ.
CURRENT MILESTONE: Independent review of the separately versioned corrected-reanalysis artifact and its residual accounting.
CURRENT NUMERICAL RESULT: Both occupancies retain 2,000 valid draws. Maximum direct-versus-matched reconstruction residual is `2.132e-14`. At p=0.30: instantaneous=11.336444, signed return=3.728178, P=1.601888, return residual=2.126289. At p=0.45: instantaneous=3.114937, signed return=27.883944, P=1.370184, return residual=26.513760. The original T025 disposition remains INCONCLUSIVE.
BLOCKERS: No technical execution blocker remains. Independent reviewer assessment is required before any scientific claim or further task.
NEXT STEP: Reviewer independently checks `results/CORRECTED_REANALYSIS.json`, its provenance, and the preserved original classification.
GIT BRANCH: agent/physics-research-codex/9c62b119bc40
LATEST COMMIT: 6b37c61eef3c12877a185d00d8717e2c1d7fc219 (bounded analytical check)
