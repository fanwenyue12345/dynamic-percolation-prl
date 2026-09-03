# T022 independent-review handoff

`RESULTS.json` contains only the preregistered result fields. Verify all 32
raw-record hashes and immutable source identities in
`data/processed/provenance.json`; the raw packet is retained at
`data/production_raw/`. Confirm the frozen decision directly:

- all four reconstruction z-scores are `<=2`;
- the joint fractions for both `Delta M` and `W` are `0.6395`;
- `0.20 < 0.6395 < 0.80`, so the prespecified outcome is INCONCLUSIVE.

This control must not be presented as a mechanism confirmation or a
falsification; it supplies no basis for adding a fit, diagnostic, or
parameter point after the fact.
