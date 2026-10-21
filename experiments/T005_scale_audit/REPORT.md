# T005 bounded fixed-probe scale audit — completed report

## Scientific question and hypothesis

This bounded external-validity audit asks whether T003-style fixed-probe
structural memory and parity-resolved walker-return memory are materially
changed by moving from `M=100` to manuscript-production `M=200`, while holding
the local bond renewal time at `tau_bond=100`.  The preregistered hypothesis is
an agreement test only; it does not assume that either size restores a
fixed-probe predictor.

## Frozen protocol

The four conditions are `M=(100,200)` crossed with `p=(0.38,0.50)`, with eight
independent run IDs each, `gamma=1`, 64 walkers, probes on spacing 10,
`max_lag=1000`, and record lengths 2000 (M100) / 4000 (M200).  `p=0.50` is the
square-lattice bond critical point and a manuscript density.  Burn-ins are 20
and 40 renewal times respectively; they establish the scope as stationary
local correlations, not a claim of full critical-cluster traversal.  Every lag
uses 128 deterministic evenly spaced time origins (or all available origins).

`Q_structural` is the T003 degree-normalized five-component fixed-probe kernel
autocorrelation, normalized with its matched all-distinct-run null.  The return
curves are T003's separate even and odd two-lag envelopes.  A structural
threshold time needs 16 following lags below `e^-1`; each return threshold
needs eight following same-parity samples below its own first-envelope value
times `e^-1`.  Missing crossings are right-censored.

Run ID is the only outer uncertainty unit.  Each condition uses 500
nonparametric run-ID bootstrap draws with a reweighted, recomputed structural
null.  A metric agrees only if at least 90% of lags have a size-difference 95%
interval containing zero, no preregistered persistent non-overlap block occurs
(16 structural / 8 parity lags), and its decay-time difference has an
uncensored 95% interval containing zero.  A density agrees only if all three
metrics do.

## Main numerical result

All observed and bootstrap threshold times were uncensored.  The threshold
summaries themselves overlap across size:

| p | metric | M100 | M200 | M100-minus-M200 bootstrap 95% interval |
|---:|---|---:|---:|---:|
| 0.38 | structural | 82 | 83 | [-3, 2] |
| 0.38 | even return | 40 | 40 | [-2, 4] |
| 0.38 | odd return | 17 | 17 | [-4, 2] |
| 0.50 | structural | 82 | 82 | [-1, 2] |
| 0.50 | even return | 24 | 28 | [-8, 6] |
| 0.50 | odd return | 7 | 7 | [-2, 0] |

However, the predefined complete-curve rule classifies both densities as
size-disagreeing: `p=0.38` structural-curve interval overlap is 0.8981, below
the 0.90 minimum; `p=0.50` odd-return overlap is 0.8818, below 0.90.  The
other four metric overlap fractions are 0.9279, 0.9339, 1.0000, and 0.9218.
Thus the result is not a threshold-time disagreement; it is a strict,
predefined full-curve uncertainty decision.

## Branch recommendation and interpretation

Use `M=200` for all subsequent scientific tests.  `M=100` is insufficient for
the production mechanism under the precommitted scale rule.  This conservative
branch does **not** say the fixed-probe predictor fails or succeeds at M200:
T004's frozen temporal-surrogate negative result remains accepted only in its
own tested scope, and this audit is not a repair attempt.

## Outputs and provenance boundary

- `tables/condition_curves.csv` contains all 7,996 structural/even/odd curve
  points with run-bootstrap 95% intervals.
- `tables/decay_summary.csv` contains every threshold estimate, interval, and
  censor count.
- `tables/size_comparison.csv` contains the predefined decision quantities.
- `data/processed/provenance.json` records the frozen recorder/config SHA-256
  values, each raw stream's metadata and SHA-256, byte counts, and reduced-data
  SHA-256 values.

The 96 raw files are intentionally Git-ignored.  Versioned provenance makes
their identities auditable and the scripts regenerate them deterministically;
direct byte-level verification still requires delivery of the raw directories.

## Reproduction

```bash
python3 -m unittest experiments/T005_scale_audit/tests/test_t005_analysis.py -v
python3 experiments/T005_scale_audit/run_audit.py
```

The runner never overwrites an existing raw run directory. It recompiles,
re-reduces all four retained raw conditions, checks frozen source/config
checksums during aggregation, and rewrites the versioned processed outputs.
