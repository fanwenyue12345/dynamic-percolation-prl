# Four fitted MSD and alpha figures

- Question: how well the valley model describes dynamic-lattice transport at `p=0.380` and `p=0.500` for each displayed renewal time `tau`.
- Data: ensemble MSD and alpha files from `pbc_valley_analysis/emsd_all_localmc_pbc200`, with fitted parameters from `pbc_valley_analysis/figs_valley_all200/valley_fit_summary.csv`.
- Filtering: `tau=300` and the static `tau=10^8` case are excluded, consistently with the data-only submission figures.
- Model: `MSD(t) = xi2 [1-exp(-(t/t_xi)^alpha0)] + 2 Dinf t`; its analytic logarithmic slope is `alpha_fit = [alpha0 u exp(-u)+rho]/[1-exp(-u)+rho]`, with `u=(t/t_xi)^alpha0` and `rho=2Dinf t/xi2`.
- Axes and markings: MSD panels use log-log axes; alpha panels use a logarithmic time axis.  A colour identifies `tau`; solid curves are simulation data and same-colour dashed curves are the corresponding fit.  The dotted alpha reference is `alpha_eff=1`.
- Limitation: the dashed curves visualize agreement with parameters fitted from the same MSD data.  They are not an independent validation, and deviations at early/late times should not be overinterpreted.
