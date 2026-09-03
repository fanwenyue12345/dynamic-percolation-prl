# T014 original-alpha valley validation

This directory validates the historical manuscript local-alpha estimator on
existing T011 EMSD curves.  It contains no simulator and creates no new
trajectories.  Read `PREREGISTRATION.md` and inspect the sealed
`FROZEN_PACKET.json` before running the confirmation script.

Planned reproduction commands:

```bash
python -m unittest experiments/T014_original_alpha_valley_validation/tests/test_original_alpha_validation.py -v
python experiments/T014_original_alpha_valley_validation/scripts/confirm_original_alpha.py experiments/T014_original_alpha_valley_validation
```

The final report will state estimator equivalence, hashes, fixed intervals,
run-ID bootstrap results, and the bounded PASS/FAIL decision.
