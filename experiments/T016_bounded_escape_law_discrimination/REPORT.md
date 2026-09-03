# T016 bounded finite-horizon escape-law discrimination

## Question and sealed scope

Can the sealed T010/T015/T001 packet discriminate a compact, physically
specified set of finite-horizon escape-clock relations? The answer is limited
to the three no-fit candidates sealed in `FROZEN_CANDIDATES.json` before the
T015 summary was compared. It is not a search for a size or tau law, and it
does not relabel `k_eff,H` or `D_episode,H` as asymptotic quantities.

The sealed quantities are `k_eff,H=1/RMST_H`,
`K=k_eff,H*t_explore=t_explore/RMST_H`, and, only when T015 resolves the
lag-32 correlation factor, `D_episode,H=k_eff,H*m2*g_corr/4`. The transformed
equal-run RMST bootstrap interval is used only as a fixed uncertainty proxy
for `K`; it is not a new fit or an interval for a different estimator.

## Frozen candidates and falsifiable predictions

Let `x=tau_bond/t_explore`.

| candidate | finite-horizon time relation | prediction for K | parameter source | physical content |
|---|---|---:|---|---|
| C1 static exploration | `t_candidate=t_explore` | `K=1` | same-bin T001 p=0.38 spectral clock | exploration alone limits escape |
| C2 bond renewal | `t_candidate=tau_bond` | `K=1/x` | T010/T015 bond correlation time | bond renewal alone limits escape |
| C3 serial clocks | `t_candidate=t_explore+tau_bond` | `K=1/(1+x)` | sum of independently defined clocks | exploration and renewal are sequential bottlenecks |

For resolved-correlation rows only, each candidate also predicts
`D_episode,H=m2*g_corr/(4*t_candidate)`. There is no adjustable multiplier,
regression, interpolation, or fitted exponent. A candidate is incompatible
for a row when its exact `K` prediction lies outside the frozen transformed
equal-run RMST interval.

## Existing-data result

There are 10 rate-eligible rows: five T001-supported size bins at each of the
two existing tau values. Five rows also resolve `g_corr`, so only those have
an episode-diffusivity comparison. All three candidates are incompatible in
10/10 rate rows (0/10 compatible), including the two-tau shared `[32,63]`
bin:

| tau | K observed (proxy 95% interval) | C1 | C2 | C3 |
|---:|---:|---:|---:|---:|
| 1000 | 9.700 [9.588, 9.814] | 1.000 | 2.546 | 0.718 |
| 10000 | 1.889 [1.632, 1.963] | 1.000 | 0.255 | 0.203 |

For the same resolved rows, the candidate `D_episode,H` values differ from
the measured finite-horizon value by exactly the corresponding `K` mismatch;
no `D` comparison is reported where `g_corr` is unresolved. The full rows are
in `production/analysis/candidate_comparison.csv`.

## What existing data do and do not discriminate

The two existing tau conditions are sufficient to falsify this pre-specified
three-candidate, zero-parameter family. No additional tau simulation is
requested: a new tau cannot rescue any member without changing its frozen
relation or adding a parameter. The appropriate next step, if desired, is a
human-approved replacement candidate question and only then a targeted design.

The data do not identify a universal relation, select a unique mechanism, or
determine an asymptotic `k_escape` or `D_infinity`. T001 static support remains
limited to the listed bins, and the `D_episode,H` statement remains restricted
to its five resolved-correlation rows. No trajectories, new tau values, alpha
calculations, or fits were performed.

## Reproduction

```bash
python -m unittest discover -s experiments/T016_bounded_escape_law_discrimination/tests -v
python experiments/T016_bounded_escape_law_discrimination/scripts/analyze_candidates.py experiments/T016_bounded_escape_law_discrimination
```
