# T010 Phase-B independent-review packet

## Frozen inputs

Phase B used the reviewed `5cc7f7446dc00531fe534d0f2d1024eabfab7cba`
protocol and compiled source identifier.  Its scope is exactly `M=200`,
`p=0.38`, `gamma=1`, `H=100000`, 16 independent run IDs and eight walkers per
run, for tau=1000 and 10000 only.  Every data-file digest is in
`production/analysis/provenance.json`.

## Required independent checks

- Confirm the post-renewal/post-walker frozen-set episode timing and the
  unmodified definition of right censoring.
- Confirm that only run IDs enter the 10,000-resample bootstrap and that all
  lagged increment pairs are walker-local.
- Recompute the restricted KM mean, lag-32 Bartlett closure, and direct
  unweighted OLS slope over `[25000,100000]` from the raw records.
- Check the exported MSD identity, retained cross term, alpha rule, and PASS
  rule without any replacement cutoff or route extension.

## Submitted Phase-B decision

The frozen script reports PASS at tau=1000 and tau=10000.  The decisive paired
closure intervals are `[-0.002337, 0.000710]` and
`[-0.000275, 0.000218]`, respectively, for `D_episode-D_direct,H`.  This is
the bounded cluster-episode closure decision only; it does not reopen T007,
T008, or T009.
