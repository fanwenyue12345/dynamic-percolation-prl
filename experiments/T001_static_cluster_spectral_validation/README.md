# T001 — Static Cluster Spectral Validation

## Scientific question

For an undirected, connected, finite, non-wrapping square-lattice bond cluster
with the degree-normalized random walk, do the normalized-Laplacian modes
exactly reconstruct the stationary-origin MSD, the step correlation, and its
Green--Kubo cancellation?

## Hypothesis

The exact identities in `docs/validation/static_cluster_spectral_validation_codex.md`
hold to the stated numerical tolerances when PBC geometry is unwrapped and the
`nu=-1` bipartite mode is retained.

## Scope

This task contains only fixed-static-cluster checks. It excludes bond renewal,
escape, dynamic-lattice observables, KWW fits, diffusion constants, and
critical-collapse analysis.

## Method and definitions

Every accepted cluster is connected, has `2 <= s <= 200`, and is non-wrapping.
PBC geometry is BFS-unwrapped before any distance is evaluated. The random walk
uses no self-loops or laziness:

\[
P_{ij}=A_{ij}/k_i,\qquad \pi_i=k_i/\sum_jk_j,
\qquad S=D^{-1/2}AD^{-1/2}.
\]

`numpy.linalg.eigh(S)` supplies the complete spectrum, including negative and
`nu=-1` modes. With `phi_n=u_n/sqrt(pi)`, the implementation computes
`B_n=(sum_i pi_i f_x(i) phi_n(i))^2+(sum_i pi_i f_y(i) phi_n(i))^2` and tests
Parseval, the exact discrete spectral MSD, the MSD second-difference
correlation, Green--Kubo reconstruction, the finite-difference slope identity,
adjacent-time parity averaging, and the closed-form Abel sum. No continuum
replacement of `nu^t` is used.

## Parameters and environment

- Seed: `20260831`.
- Random batch: `M = 16, 24, 32`; `p = 0.30, 0.38, 0.44`; 15 accepted clusters
  for each `(M,p)` pair (135 total).
- Exact times/lags: 0--50 (with one extra MSD time for a second difference).
- Monte Carlo: stationary starts, 20,000 independent trajectories per cluster,
  51 times, all five canonical finite clusters plus five random clusters.
- Exact tolerances: row and detailed balance `<1e-12`; Parseval, MSD,
  correlation, Green--Kubo, C0, slope, and parity identities `<1e-10`;
  maximum relative MSD error `<1e-9`; Abel limiting residual `<1e-6`.

## Reproduction

From this directory, create the local environment and run:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/run_full_validation.py
.venv/bin/pytest -q
```

The generated `outputs/validation_report.md` records environment versions,
seeds, numerical results, figure contracts, and final acceptance status.

## Outputs

- `outputs/tables/canonical_validation.csv` and
  `outputs/tables/random_cluster_validation.csv`: all per-cluster acceptance
  values and PASS/FAIL states.
- `outputs/tables/*timeseries.csv`, `abel_values.csv`, and
  `monte_carlo_validation.csv`: numerical data used by the figures and the
  trajectory check.
- `outputs/figures/V1...V6` (PNG at 600 dpi and PDF): exact parity, three-way
  MSD, correlation, cancellation, Abel, and batch-error figures.
- `outputs/counterexamples/`: populated automatically with graph, unwrapped
  coordinates, eigenvalues, residuals, and failed identities if any check fails.
- `outputs/validation_report.md`: the authoritative task result.

## Main result and interpretation

The reproducible run validates all required exact identities for the five
finite canonical cases (including a PBC-crossing, non-wrapping cluster) and 135
random finite non-wrapping percolation clusters. It shows that raw bipartite MSD
can oscillate forever through `nu=-1`, while its adjacent-time average has the
analytic plateau `2 Rpi^2`. The Abel-regularized negative return correlations
cancel the one-step term, so a fixed finite cluster has zero long-time diffusion
in the specified sense.

## Limitations and open questions

This is an exact static finite-cluster validation, not an analysis of renewing
networks. It does not establish a dynamic memory kernel, an escape mechanism,
or any `tau_bond` dependence. Monte Carlo is a finite-sampling cross-check and
is not used as the exact reference.
