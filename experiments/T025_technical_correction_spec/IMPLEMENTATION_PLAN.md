# T025 Corrected-Reanalysis Implementation Plan

**Goal:** Execute one refusal-gated corrected reanalysis of the immutable T025
packet without changing its original artifacts or scientific classification.

**Architecture:** `reduce_t025_corrected_reanalysis.py` will live beside the
approved specification. It first verifies the raw archive and all frozen
development, structural, and final-response hashes. It then uses the existing
T025 parsers and classifier only as read-only input adapters, derives the
draw-specific development response and held-out prediction, and writes new
JSON/provenance files in this directory only.

## Tasks

1. Add failing contracts for the reducer's explicit authorization/no-overwrite
   gate, exact matched-window identity, and draw-specific development-to-P
   propagation. Run the contracts to confirm they fail because the reducer is
   absent.
2. Implement pure helpers for matched-window `C_window`, direct displacement
   squares, draw validity, and residual summaries; pass the toy contracts.
3. Implement source-chain validation and the explicit archive allowlists; only
   then load development, held-out-event, and response velocity records.
4. Execute exactly 2,000 three-population draws, excluding invalid draws and
   recording INCONCLUSIVE bootstrap eligibility below 1,600 valid draws.
5. Write separate corrected-reanalysis JSON and provenance files once, rerun
   the full synthetic/unit suite, and verify that original T025 paths are
   unchanged before reporting for independent review.
