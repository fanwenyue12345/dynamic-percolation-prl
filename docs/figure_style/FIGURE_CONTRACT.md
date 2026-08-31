# Submission fit-parameter scatter figure

- Question: how the fitted localisation scale, filling time, and early-time exponent vary with bond probability `p` before the critical point.
- Data: `pbc_valley_analysis/figs_valley_all200/valley_fit_summary.csv`, one accepted MSD fit per `(p, tau)` pair.  Rows with `p > 0.5`, `tau = 300`, or `tau >= 10^8` are excluded.
- Observable: the fit parameters `xi2`, `t_xi`, and `alpha0` recorded in the CSV.  No values are re-fit by the submission plotting script.
- Formula used for the source fits: `MSD(t) = xi2 [1 - exp(-(t/t_xi)^alpha0)] + 2 Dinf t`.
- Axes: each panel uses horizontal `p`; vertical axes are respectively `xi^2`, `t_xi` (logarithmic), and `alpha0`.  Colour identifies `tau`; every marker is one available table row.  Markers are deliberately not connected.
- Interpretation: the scatter displays the tau-dependence and spread of the fitted parameters up to `p = 0.5`; it does not establish a scaling law.
- Limitation: these are parameters inferred from fits, not direct observables.  The approach to `p = 0.5` can be affected by finite-size and fit-quality effects.
