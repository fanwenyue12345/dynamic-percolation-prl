# T017 finite-horizon descriptive correlation packet

## Scope and immutable inputs

This packet uses only the 24 frozen T002 processed per-run correlation curves (three conditions x eight run IDs). The sealed input data commit is `74fdd30e299937af266ab5b19bc3e93e24f33bc7`; the reviewed correction commit is `86c7e4e91fa1197c05a07c79671638917b50ee50`; the source identifier is `b119684905ff497460881cca964a90167dbcfa82`. `input_validation.csv` records a SHA-256, exact-schema, complete-lag check for every curve. `provenance.json` from T002 is checked for every condition/run and no raw velocity archive is retrieved.

## Definitions and inference frozen before calculation

For each run, `C(k)` is the stored `velocity_correlation`. The exact reported finite partial sum is `S(T) = C(0) + 2 sum_(k=1)^T C(k)`, evaluated only for `0 <= T <= 256`. Odd and nonzero-even contributions use `2 C(k)`. The observed lag interval `128..256` was frozen before calculation and is reported as a descriptive finite-lag window only. It is **not** a tail fit, a `k -> infinity` limit, or an asymptotic transport estimate.

The primary 95% uncertainty intervals are `10000` independently resampled condition-level run-ID bootstrap replicates; differences independently resample their dynamic and static conditions. `paired_tau100_sensitivity.csv` is a distinctly secondary matched-run common-seed sensitivity and is not used for primary inference.

## Finite-horizon summaries

| condition | S(256) mean | primary 95% interval | mean C(k), observed k=128..256 |
|---|---:|---:|---:|
| static | 0.166135 | [0.137273, 0.191415] | 0.001209 |
| dynamic_tau100 | 0.091173 | [0.083655, 0.098613] | 0.000037 |
| fast_tau10 | 0.284135 | [0.258951, 0.307734] | 0.000034 |

The full lag-resolved values and all parity decompositions are in the CSV tables. The terminal values above are finite-horizon summaries only. They neither establish a long-lag limit nor identify `Q_tr`, a mechanism, a prediction, or `D_infinity`.

## Figure contracts and validation

`figures/correlation_and_partial_sum.svg` asks how the three observed correlation curves, their dynamic-minus-static differences, and their exact finite partial sums vary across all stored lags. Its x axes are lag/horizon `0..256`; y axes are the plotted correlation or partial sum; gray regions mark the predeclared observed `128..256` window. It provides no extrapolation.

`figures/parity_contributions.svg` asks how `C(0)`, odd-lag, and nonzero-even-lag terms contribute exactly to observed `S(256)`. Bars are condition means and whiskers are the primary independently resampled run-ID 95% intervals. This is a parity-resolved accounting of the finite sum, not a mechanism assignment.

The vector SVG files are the authoritative figures. PDF and PNG renderings are generated when the local `sips` renderer accepts the SVG input. The plotting source uses a white background, full frame, serif typography, and no grid, following `docs/figure_style/PLOT_STYLE_GUIDE.md`.

## Limitations

T002 archived raw velocity records are intentionally absent from this checkout, so this packet is reproducible from sealed processed curves rather than a fresh raw-trajectory reconstruction. That is a strengthening reproducibility limitation. The data are at `M=100`, while T010's episode packet is at another scale and is untouched here. No claim is made about a correlation/escape bridge.
