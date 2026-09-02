# T004 Temporal-Surrogate Intervention Progress

TASK: T004 — paired temporal surrogate at `tau_bond=100`

STATUS: COMPLETED

LAST UPDATE: 2026-09-02

COMPLETED MILESTONES:

- Frozen the intervention, analysis, bootstrap, acceptance, raw-data boundary,
  and source configuration in commit `f5bebb307f88cac71daf53c1e7d1808c7e9ea7c3`
  before any T004 trajectory generation.
- Added tested paired-bootstrap estimator helpers in commit
  `5a7559c4c3c12d138d73d8c491eb3e7bde856a9c`.
- Compiled the full-frame recorder and completed overwrite-protected run-01
  smoke generation: `frames.bin` (20,480,000 bytes), `permutation.bin`
  (4,096 bytes), and two 131,072-byte velocity streams.
- Regenerated the absent ignored run-01 raw directory and generated paired
  runs 02--08 without overwriting any raw directory; validated every full-frame
  derangement, raw dimension, source identity, and arm-specific checksum.
- Added a two-arm C++ reducer and Python paired aggregator, then completed the
  frozen 2,000-draw paired run-ID bootstrap.
- Independent implementation review identified and corrected a provenance
  gap: the aggregation now pins recorder/config commits and SHA-256 identities,
  records raw byte layout, and guarantees 2,000 retained non-singleton draws.

CURRENT MILESTONE: Completed frozen protocol and preserved the outcome package for independent review.

CURRENT NUMERICAL RESULT: chronological `(t_struct,t_ret_even,t_ret_odd)=(83,40,17)`;
surrogate `(1,6,3)`; structural and joint-return paired-bootstrap fractions
are both `1.000000`, with zero observed/bootstrap censoring and
`accepted=true` under the pre-registered signature.

BLOCKERS: No computational blocker.  The earlier ignored run-01 smoke bytes
were unavailable in this checkout, so they could not be byte-compared with the
deterministically regenerated run-01 record.

NEXT STEP: Independent scientific review of the narrow temporal-necessity result.

GIT BRANCH: agent/physics-research-codex/t004-temporal-surrogate

LATEST COMMIT: 84ea5261938f4ec9dd560f10d3c97c123b840b37 (provenance correction staged for commit)
