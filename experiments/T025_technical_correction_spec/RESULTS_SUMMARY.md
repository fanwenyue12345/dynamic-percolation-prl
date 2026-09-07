# T025 corrected reanalysis — technical result

## Question and method

This authorized, separately versioned reanalysis corrects only the T025
uncertainty propagation and finite-record reconstruction.  It verifies the
four immutable original artifacts before response access, then uses 2,000
fixed-seed, three-population run-level draws.  In each draw it recomputes the
development response `delta[m]`, the held-out dynamic prediction `P[r]`, and
the dynamic-minus-static response.

The direct displacement-square calculation is independently checked against
the fully matched finite-window reconstruction.  For each run, the reported
signed return contribution is the full off-diagonal velocity-pair sum using
the same displacement windows as the direct MSD.

## Reproduction

From the repository root:

```bash
python3 -m unittest discover -s experiments/T025_technical_correction_spec/tests -v
python3 experiments/T025_technical_correction_spec/reduce_t025_corrected_reanalysis.py \
  --execute-authorized-t025-corrected-reanalysis
```

The reducer refuses a missing authorization flag and refuses an existing
correction result path.  It does not write to the original T025 directory.

## Source verification

The output provenance records the verified original hashes:

- raw archive: `0f8912f22e727710b2988b55c662d11de963e32cc7a31608d0ee27d50f517017`
- development response: `a87773269953a092384035ea285f0cf96f7d6a96658f4fb9916c5616bfed9983`
- held-out structural prediction: `e055708e3a1b9b627de6cd6c717033ee2215fc2111d0c5a9dde6852b576c7566`
- original final response: `2c61a9e6fc3d92d895d2cd3d08d110d59188edc89e0c519de0e3ba1daeab1fc2`

The correction result SHA-256 is
`453077e7f4b7c5eb5eb780994efb9b96cb43b4d6df2e97b43377848a123dd67b`.

## Numerical output

All 2,000 draws are valid at both occupancies.  The maximum per-run
direct-versus-matched reconstruction residual is `2.132e-14`.

| occupancy | H DeltaC_window(0) | signed return DeltaB | P | DeltaB - P | DeltaM - P | DeltaM - (H DeltaC_window(0) + P) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| p=0.30 | 11.336444 | 3.728178 | 1.601888 | 2.126289 | 13.462733 | 2.126289 |
| p=0.45 | 3.114937 | 27.883944 | 1.370184 | 26.513760 | 29.628697 | 26.513760 |

These are bootstrap means; their standard deviations and frozen draw
provenance are in `results/CORRECTED_REANALYSIS.json`.  The auxiliary residual
is explicitly not the original event-only prediction.  Its equality to the
return residual is the exact matched-window identity
`DeltaM = H DeltaC_window(0) + DeltaB`, not an added physical closure.

## Interpretation and limits

This output validates the technical reconstruction and propagates development
uncertainty.  It does not change the original T025 INCONCLUSIVE classification,
establish a new physical mechanism, or add any model term.  Independent review
is required before making a scientific claim from the corrected residuals.
