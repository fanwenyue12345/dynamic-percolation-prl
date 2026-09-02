# T010 Frozen-inventory alpha-valley reassessment

## Scientific question

Can one common, renewal-scaled Green--Kubo memory shape predict the full
parity-regularized alpha valley in an independent existing-data holdout, without
new trajectories or condition-specific replacement functions?

## Frozen hypothesis and split

The sole candidate is

\[
[K(t)-K_\infty]/[K(0)-K_\infty]=\Phi(t/t_m),\qquad t_m=b\tau_\mathrm{bond}.
\]

The complete committed T002 run-resolved inventory at p=0.38 is frozen:
eight `fast_tau10` runs are training, eight `dynamic_tau100` runs are holdout,
and the eight static runs remain the validated baseline only.  The training
half-height fixes b; its piecewise-linear normalized curve is the only
allowed master shape.  No curve-specific shapes, post-hoc time rescaling, new
trajectories, or new observables are permitted.

## Method and uncertainty

The source is the per-run stationary Green--Kubo MSD and velocity correlation
curves from T002, with a 256-step horizon.  The two-step parity convention is
defined in `config.json` and `exact_theory.md`.  Every uncertainty is a
2,000-resample bootstrap over the eight independent run IDs; walker streams
are never treated as independent replicates.

Because the validated T002 record explicitly does not establish an asymptotic
diffusion coefficient, `K_tail_193_255` is a finite-window diagnostic only,
not the asymptotic 4D-infinity.  It is nevertheless used in the diagnostic normalized plot
tables in the most permissive possible way: its value is supplied separately
for the held-out condition rather than fitted as a replacement function.

## Result: NO-GO

The T010 result is an unambiguous **NO-GO for the proposed PRL master law**.
The training half-height is tm = 2.2475 +/- 0.0011, so the frozen linear
renewal scaling predicts the holdout minimum at
(t-min = 77.19 +/- 0.33), with alpha-min = 0.3673 +/- 0.0012.  The held-out
data instead give t-min = 8.909 +/- 0.039 and
alpha-min = 0.56654 +/- 0.00009.  The entire early holdout alpha curve is
also incompatible with the extrapolated master shape (for example, the
prediction-minus-data residual at t=9 is
0.43167 +/- 0.00010.  No condition-specific repair is allowed.

Independently, the missing validated D-infinity means the predeclared
long-time Green--Kubo-residual criterion cannot be met by this inventory.  The
negative conclusion therefore applies both to the tested diagnostic law and to
the stronger PRL claim it was designed to support.  It does not reopen T001,
D001, or T002, and does not weaken their validated scoped results.

## Outputs

- `exact_theory.md` — joint-Markov projection, exact identities, conditional
  theorem, and parameter-free alpha formula.
- `literature_novelty_boundary.md` — prior crossover-scaling boundary and
  claim restriction.
- `tables/cancellation_sum_rule.csv` — per-run finite-window cancellation
  quantities, including the raw Green--Kubo sum.
- `tables/normalized_K_master_curves.csv` — frozen training and holdout
  normalized slopes.
- `tables/alpha_holdout_predictions.csv` — full holdout alpha/K/MSD prediction
  and run-bootstrap uncertainty.
- `tables/analysis_summary.json` — machine-readable split, metrics, and
  decision.

## Reproduction

From the repository root, without generating trajectories:

```bash
python3 -m unittest experiments/T010_alpha_valley_reassessment/tests/test_alpha_master.py -v
python3 experiments/T010_alpha_valley_reassessment/analyze_t010.py
```

## Limitations and interpretation

T010 has only one density and two dynamic renewal times, both inherited from
the finite 256-step T002 pilot.  It cannot settle asymptotic transport or
novelty by itself.  What it does settle is narrower and decisive: the frozen
common-shape, linear-τ scaling candidate cannot be presented as the law of
the alpha valley.  Exact Green--Kubo identities and the conditional mathematical
valley theorem remain valid; causal and universal-law interpretations remain
excluded.
