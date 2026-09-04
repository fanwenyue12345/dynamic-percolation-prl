# T025 preregistration — event-rate-weighted Green--Kubo accounting

## Scope lock

T025 is an accounting test of the frozen T023 changed-mask event, not a new `Q_tr` fit, matching scheme, lag-kernel search, amplitude/intercept fit, or parameter scan. Conditions are frozen at `M=100`, `gamma=1`, `tau_bond=50`, `p=0.30,0.45`, 64 tagged walkers, 512 burn-in steps, `T=1024` recorded steps, and `H=256`. No collection or response access is authorised by Stage A.

## Outcome-independent exhaustive origin classes

For every walker `a` and every origin `t` with `0 <= t <= T-H`, read only the T023 event fields: pre-mask `m`, renewal-attempt count `n`, and post-mask `m'`.

| Class | Exact rule | Treatment |
| --- | --- | --- |
| `E_m` | `m != m'` and its run has at least one `U_m` | matched changed event |
| `E_unmatched` | `m != m'` but its run has no `U_m` | explicit changed-event residual |
| `U_m` | `n > 0` and `m == m'` | exact T023 attempted-unchanged control |
| `N` | `n == 0` and `m == m'` | no-attempt residual |
| `X` | every remaining state, malformed mask, or missing field | hard protocol error |

The first four classes are exhaustive and mutually exclusive for a valid record. The T023 bit convention and matching remain unchanged: east/south/west/north are 1/2/4/8, and control matching is exact on the full pre-mask. No future velocity, displacement, correlation, or transport result enters this partition.

## No-fit accounting estimator

For one origin, define the future return-memory budget

`B[a,t] = 2 sum_(ell=1)^(H-1) (H-ell) v[a,t] dot v[a,t+ell]`.

For development run `r` and mask `m`, set `d[r,m] = mean(B | E_m,r) - mean(B | U_m,r)`. A mask is development-supported only if both classes occur in at least four of the six development IDs; its frozen response `delta[m]` is the equal-run mean of `d[r,m]` over supporting runs. There is no event-count weighting, fitted coefficient, intercept, rescaling, lag shift, or post-hoc stratum choice.

For held-out run `r`, with `O[r]` the full eligible origin set, calculate from event records alone `pi[r,m] = count(E_m,r)/count(O[r])` and freeze the prediction `P[r] = sum_(m in S_dev) pi[r,m] delta[m]`. `S_dev` is the development-supported mask set. `P` is the sole prediction for both return-memory-budget and direct-MSD release.

The response targets, accessed only after the held-out `P` file is hash-locked, are `DeltaB = mean(B_dyn)-mean(B_fr)` and `DeltaM = MSD_dyn(H)-MSD_fr(H)`. The Green--Kubo identity `DeltaM = H [C_dyn(0)-C_fr(0)] + DeltaB` is checked without modifying `P`. Thus the instantaneous term is an explicit residual, never a calibration.

## Residuals and no-double-count rule

This is a bounded approximation rather than an exact causal decomposition of dynamic-minus-frozen transport. Report, without adding a correction, `R_B = DeltaB-mean(P)` and `R_M = DeltaM-mean(P)`. Required residual provenance is: `U_m` baseline shifts, `N` origins, `E_unmatched` origins, development-unsupported masks, and `H DeltaC(0)`.

There is no sum over event windows. Each walker-time origin receives exactly one class and contributes one `B[a,t]` only to that class mean. The velocity pair `(t,t+ell)` is attributed to origin `t` and lag `ell` only; an adjacent origin uses a different pair. Shared velocity samples are part of the stationary multiple-origin estimator, not repeated credit for a later event. This one-origin/one-class assignment prevents overlapping-window double counting.

The held-out supported-event coverage is `q_event = count(union_m E_m)/count(all changed origins)`. A PASS requires `q_event >= 0.80` at each occupancy; unmatched changed origins remain a disclosed residual even when omitted from `P`.

## Frozen future packet and access order

At each occupancy, the only prospective IDs are dynamic development 301--306, dynamic held-out 307--312, and frozen static reference 401--406. Every new dynamic record must contain the unmodified passive T023 event schema plus velocity; static records use the validated velocity schema. The development phase may read only development dynamic records to freeze `S_dev` and `delta`. The next structural phase may read only held-out event records and commit hash-locked `P` plus class counts. Only then may a response phase read held-out/static velocities. Existing T023/T024 payloads are permanently ineligible substitutes.

## Run-level uncertainty and decision rules

Run ID is the outer uncertainty unit; walkers, origins, windows, and lags are not independent replicates. Use exactly 2,000 bootstrap draws with seed `20260904`. Independently resample six development, six held-out dynamic, and six static-reference IDs within each occupancy. Recompute `delta` only from resampled development IDs, then compute `P`, `DeltaB`, and `DeltaM`. A draw missing a required supported development mask is invalid. Fewer than 1,600 valid draws is INCONCLUSIVE.

For `Y` in `{B,M}`, define `z_Y = abs(mean_bootstrap(R_Y))/sd_bootstrap(R_Y)`; zero standard deviation is zero only for an exactly zero residual and otherwise a hard error. The established direct/Green--Kubo reconstruction uses its frozen outer-run `|z| <= 2` check.

- **PASS:** both occupancies have six usable IDs in every set, at least 1,600 valid draws, `q_event >= 0.80`, valid schemas/provenance, direct/Green--Kubo `|z| <= 2`, and both `z_B <= 2` and `z_M <= 2`.
- **FAIL:** technical checks and coverage pass, and at both occupancies either `z_B >= 5` or `z_M >= 5`, with the same signed residual in at least 95% of valid draws. This establishes that the immediate changed-mask contribution is insufficient as the quantitative accounting variable under this frozen construction.
- **INCONCLUSIVE:** every other outcome, including existing-packet reuse, insufficient classes/runs/draws, a failed reconstruction, partial-occupancy agreement, or an ambiguous residual. It authorises no added point, horizon, fit, observable, or estimator revision and returns to a human decision gate.
