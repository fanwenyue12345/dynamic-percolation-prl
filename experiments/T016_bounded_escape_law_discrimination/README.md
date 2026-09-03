# T016 bounded finite-horizon escape-law discrimination

This task uses only the sealed T010/T015/T001 materials. Before any derived
comparison is read, `FROZEN_CANDIDATES.json` seals exactly three no-fit,
dimensionally consistent finite-horizon candidates. They predict the
dimensionless rate `K=k_eff,H*t_explore` and, where T015 resolves `g_corr`, the
corresponding finite-horizon episode diffusivity
`D_episode,H=k_eff,H*m2*g_corr/4`.

This is a falsification exercise, not a formula search. It never identifies
`k_eff,H` or `D_episode,H` with an asymptotic quantity.

The sealed comparison produces 10 rate-eligible rows and five
resolved-correlation diffusivity rows. `REPORT.md` records the result and its
scope limits; the detailed no-fit comparison is written to
`production/analysis/candidate_comparison.csv`.

Reproduce after the analysis script is present:

```bash
python -m unittest discover -s experiments/T016_bounded_escape_law_discrimination/tests -v
python experiments/T016_bounded_escape_law_discrimination/scripts/analyze_candidates.py experiments/T016_bounded_escape_law_discrimination
```
