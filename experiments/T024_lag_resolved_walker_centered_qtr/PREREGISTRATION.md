# T024 — Frozen fixed-origin Q_tr closure test

## Scope

T024 tests one outcome-independent, fixed-origin structural predictor on a genuinely unseen finite-horizon dynamic holdout. It follows T023 but does not reopen or reinterpret it. A PASS supports only the specified two-occupancy finite-horizon closure; it cannot establish unique causality, asymptotic D_infty, or broader robustness. No fit, amplitude, intercept, lag shift, smoothing, alternative lag window, threshold, denominator workaround, or extra data is permitted.

## System, IDs, and blinding

Use dynamic square lattices with M=100, gamma=1, tau_bond=50, p in {0.30,0.45}, 64 tagged walkers, 512 unrecorded burn-in steps, 1024 contiguous record steps, and H=256. At each occupancy dynamic IDs 101--106 are development-only; dynamic IDs 107--112 are the held-out response set; frozen-reference static IDs 201--206 provide the reference correlation. All are disjoint from T023 and one another. Run ID is the outer uncertainty unit.

The excluded technical preflight comprises exactly dynamic ID 100 and frozen-reference ID 200 at each occupancy. It may check metadata, schema, byte sizes, and SHA-256 hashes only. It must not reduce or inspect Q_tr, correlations, MSD, a score, or any scientific outcome, and it is not a development or holdout run.

## Passive fixed-origin structure

At each recorded time t, after bond renewal and before the unchanged walker update, record each tagged walker's current periodic coordinate. Read the four-bit local open-neighbour mask at that same fixed coordinate at every lag l=0,...,255, independent of the later walker path; write an origin block only after its entire history exists. Bits are east=1, south=2, west=4, north=8. For nonzero degree, P is the directional mask divided by degree; mask zero uses a fifth stay state of probability one. The recorder makes no RNG or distribution call and leaves update order and legacy output unchanged.

For origin mask m0 and later fixed-coordinate mask ml,

q_a,t(l) = [P(m0) dot P(ml)] / [P(m0) dot P(m0)],

and Q_tr,r(l) averages q over all complete tagged-walker origins. No velocity, displacement, return, later position, correlation, or MSD is used in the definition. The structural reducer may open only metadata.json and fixed_origin_masks.bin; it must never open velocity.bin.

## Frozen predictor and response

For every held-out dynamic run r, use C_hat_dyn,r(l)=Q_tr,r(l) * mean(C_fr,201..206(l)). There is no fitted parameter. Held-out dynamic correlations and MSD values are response-only quantities. The direct multiple-origin finite-horizon MSD and discrete Green--Kubo reconstruction use the existing validated response definitions.

## Frozen decision rule

Use lags 1..255 only and w_l=256-l. With exactly 2,000 paired held-out-run-ID bootstrap draws, compute the joint fraction f_pred for which, at both occupancies,

sum_l w_l [mean(C_hat_dyn)-mean(C_dyn)]^2 / sum_l w_l [mean(C_fr)-mean(C_dyn)]^2 < 0.80^2.

The denominator being zero is a hard protocol error; no replacement statistic is permitted. The deterministic implementation uses seed 20260904 solely to reproduce the frozen 2,000 draws. At both occupancies, the direct held-out finite-horizon MSD comparison and the existing direct/GK response reconstruction must each have paired run-level |z| <= 2.

- PASS: both reconstruction checks and both direct MSD checks pass, and f_pred >= 0.80.
- FAIL: f_pred <= 0.20, or either response reconstruction fails.
- INCONCLUSIVE: every other outcome.

This implementation and technical preflight do not authorize T024 production or response unblinding.
