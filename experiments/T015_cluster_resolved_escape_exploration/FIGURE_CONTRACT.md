# T015 figure contract

Question: how censored escape survival, hazard, displacement, correlation, and the supported exploration/escape ratio vary with initial size bin.

Data: existing T010 episode records for 16 independent run IDs at each tau=1000,10000; T001 p=0.38 exact spectral table only for static lookup.

Observables: Kaplan--Meier S(t|bin), discrete h(t|bin)=deaths/at-risk, restricted mean, and walker-local lag-32 increment factor.  No fitted survival model is drawn.

Axes: survival plots use time t and S; hazard plots use event time t and h; summary panels use power-of-two initial-size bins and the declared statistic.  Bands, if shown, are run-ID bootstrap percentile bands.

Limit: bins without T001 spectral support have no Lambda point; this is missing support, not evidence for a size law.
