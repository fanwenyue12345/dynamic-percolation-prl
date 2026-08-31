# Results Figure Transfer Design

## Scope

Only `apssamp.tex` and copied figure assets in this project will be changed. `Diffusion_in_Dynamic_Confinement(2)/main.tex` remains read-only and is used solely as the source of four existing figures.

## Source-to-target mapping

| Source figure in `main.tex` | Source assets | Destination role |
| --- | --- | --- |
| Figure 1 | `schematic.pdf`, `percolation_walks.pdf` | One two-panel model figure, placed after the lattice and walker rules in `apssamp.tex` |
| Figure 10 | `msd_M200_p0p380_fitting.pdf`, `msd_M200_p0p500_fitting.pdf`, `alpha_M200_p0p380_fitting.pdf`, `alpha_M200_p0p500_fitting.pdf`, `fit_params_Dinf_vs_p_M200_pmax0p500.pdf` | Results: dynamic MSD, effective exponent, and the KWW-plus-diffusive-tail fit |
| Figure 11 | `comparison_params_vs_p_Dinf_tau1000.pdf` | Results: fitted valley parameters versus bond occupation probability |
| Figure 12 | `perc_prob_vs_p.pdf` | Results: static wrapping/percolation reference and finite-size scaling |

## Results argument

1. **Static cluster geometry and localization.** Begin with the copied percolation-probability figure. Its sole claim is the static geometric reference: periodic clusters cross near `p_c=1/2` and obey the expected finite-size scaling.
2. **Renewal-induced escape from finite clusters.** Follow with the five-panel MSD/alpha/fitting figure. The caption identifies the confined contribution and the long-time tail but does not claim that the fit is an exact microscopic solution.
3. **Fitted transport scales.** Follow with the parameter-versus-`p` figure. It reports `xi^2`, `t_xi`, `alpha_0`, and `D_infty` as effective transport diagnostics; it does not yet interpret them through the full theory.
4. **Future extension boundary.** Keep the walker-centred cluster-sensitivity and displacement-distribution subsections empty except for their existing placeholders. A later change will add `chi_t`, accessible gain, cluster sensitivity, and the theoretical connection to escape without changing the figure numbering or the preceding logic.

## Figure and asset policy

- Copy each asset into a target-local `figures/` directory with the same filename; `apssamp.tex` references only that directory.
- Use unique labels: `fig:model_schematic`, `fig:wrapping_probability`, `fig:dynamic_msd_fit`, and `fig:fit_parameters`.
- Rewrite captions to match the target project: periodic boundaries, radial MSD, heat-bath renewal language, and the distinction between microscopic `tau_bond` and emergent escape.
- Preserve source data and plot styling; no image pixels or source `main.tex` content will be edited.

## Verification

- Confirm all copied assets exist and every `\\includegraphics` target resolves from `apssamp.tex`.
- Compile `apssamp.tex` with the available RevTeX LaTex engine; resolve any missing references, duplicate labels, or graphics errors.
- Render the resulting PDF and inspect the Model and Results pages for two-column overflow, panel readability, caption placement, and cross-reference correctness.

## Scope exclusions

- No edits to `Diffusion_in_Dynamic_Confinement(2)/main.tex`.
- No new theory, cluster-sensitivity plots, van Hove plots, bibliography expansion, or data regeneration in this change.
- This workspace contains no Git repository, so no commit can be created.
