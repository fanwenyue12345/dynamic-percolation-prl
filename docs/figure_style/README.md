# Figure-style contracts

This directory contains the authoritative figure standards for the project.
Read the relevant contract before creating, modifying, or reviewing a
scientific figure.  These documents specify presentation and figure-specific
conventions; they do not permit undocumented changes to data, model definitions,
normalization, boundary conditions, axis ranges, or figure geometry.

| File | When to use it |
| --- | --- |
| [`PLOT_STYLE_GUIDE.md`](PLOT_STYLE_GUIDE.md) | For general publication plotting rules: final-size scaling, fonts, mathematical typography, axes, legends, exports, and pre-delivery checks. |
| [`FIGURE_CONTRACT.md`](FIGURE_CONTRACT.md) | For manuscript MSD/alpha figures. It defines the covered data, model, axes, markings, interpretation, and limitations. |
| [`FIT_FIGURE_CONTRACT.md`](FIT_FIGURE_CONTRACT.md) | For the additional figure contract governing its theoretical-fit scope, including the fit-parameter scatter figure it documents. |

Apply `PLOT_STYLE_GUIDE.md` as the baseline, then apply every specialized
contract that covers the figure.  For an MSD/alpha figure with theoretical fit
curves or fit-derived quantities, read both specialized files and follow the
one whose stated scope governs each element.  If the contracts appear to
conflict, preserve the physical data and definitions, then seek an explicit
project decision before deviating from either contract.

Every final figure must be generated from a saved numerical dataset by a tracked
source script, with the required export formats and visual checks completed.
Keep exploratory figures in their `experiments/TXXX_*` record.  Move a figure
or table to `paper_assets/` only after explicit manuscript approval.
