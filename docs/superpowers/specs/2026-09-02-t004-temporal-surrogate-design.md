# T004 temporal-surrogate intervention design

## Objective

Test the necessity of temporal persistence of the bond configuration for the
finite-time structural/return-memory relation at `tau_bond=100`, without
changing the spatial bond configurations supplied to the walker.

## Intervention

Each run generates one chronological sequence of 1,024 full `100 x 100`
periodic bond frames after a 512-step renewal burn-in.  The chronological arm
uses these frames in generated order.  The surrogate arm uses exactly the same
frames once each under a deterministic, seeded Fisher--Yates derangement.  A
derangement has no fixed frame index, so frame content, the stationary bond
fraction, and the full spatial configuration are retained while inter-frame
temporal persistence is disrupted.

The two arms start from copied walker positions and consume the same precomputed
uniform move draws: one decision per walker per frame.  The only intentional
difference is therefore the time order of the network frame presented at that
decision.  The surrogate is nonphysical and is not a new Markov renewal
process; it is an intervention on temporal organization only.

## Frozen analysis and decision logic

The configuration is `M=100`, `p=0.38`, `gamma=1`, 64 walkers, fixed probes at
spacing 10, run IDs 1--8, 512 burn-in steps, a 1,024-frame analysis window,
and lag horizon 512.  The degree-normalized probe kernel, cross-run null,
parity-separated two-lag envelopes, persistence rules, and right-censoring are
identical to T003.  The outer uncertainty unit is a paired run ID.

For every one of 2,000 deterministic paired bootstrap draws, the same run-ID
multiplicities are applied to both arms.  The structural null is recomputed
from ordered distinct run pairs under those weights separately in each arm.

The pre-registered *temporal-necessity signature* requires all of:

1. chronological `t_struct` is uncensored and surrogate `t_struct=1` (the
   first nonzero lag) with its required 16-lag persistence;
2. the observed surrogate structural time is lower than chronological and at
   least 0.80 of paired bootstrap draws retain that strict inequality;
3. both observed parity-resolved surrogate return times are lower than their
   chronological counterparts and at least 0.80 of paired bootstrap draws
   retain both strict inequalities.

A missing crossing is reported as right-censored.  The test reports either the
pre-registered signature or an inconclusive/no-signature result; neither
outcome establishes a complete causal mechanism, escape, topology change, or
asymptotic diffusion.

## Audit boundary

Each ignored raw run contains `frames.bin`, `permutation.bin`, chronological
and surrogate velocities, and metadata.  Metadata stores every seed, source
commit, update-order declaration, and hashes are copied to versioned processed
provenance.  Raw bytes are intentionally not committed; byte-level audit needs
those raw directories in addition to the Git revision.
