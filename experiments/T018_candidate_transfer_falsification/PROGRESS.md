# T018 progress

TASK: T018_candidate_transfer_falsification

STATUS: COMPLETED

LAST UPDATE: 2026-09-03

COMPLETED MILESTONES:

- Read reviewer authorization and T017 record.
- Frozen the single-rate formula, rate scaling, calibration/held-out split, uncertainty unit, metrics, and PASS/FAIL rule in `FROZEN_SPEC.json` before derived outcomes.
- Wrote the three numerical-unit tests before the analysis implementation and observed the missing-module failure; all three pass after implementation.
- Validated 24 T002 processed input files against the frozen source commit, then executed exactly one tau=100 calibration and tau=10 held-out evaluation with 10,000 independent condition-level run-ID bootstrap replicates.
- Rendered and visually inspected the held-out figure in PNG and PDF formats.

CURRENT MILESTONE:

- Packet complete and ready for independent scientific review.

CURRENT NUMERICAL RESULT:

- PREREGISTERED PASS: tau=100 calibration gives lambda=2.44460175 [1.97343270, 2.93637248]. Held-out tau=10 gives R2=0.939562 [0.916654, 0.953358], RMSE=0.00706333 [0.00619927, 0.00831261], observed DeltaS(256)=+0.11799996 [0.08256599, 0.15532374], predicted DeltaS(256)=+0.22328919 [0.18799826, 0.26110027], and magnitude ratio=1.892282 [1.507129, 2.536296].

BLOCKERS:

- None.

NEXT STEP:

- Independent review of the bounded candidate result; do not modify or extend the candidate without a new authorization.

GIT BRANCH: agent/physics-research-codex/07e7ab8ca9eb

LATEST COMMIT: ab96eeccc6bf3579a6d884167e979301f689430d (analysis packet; this completion-record update follows)
