# T012 synthetic-only preflight contract

The input universe is generated deterministic fixtures only. The runner has no
command-line option for a physical input path. It writes synthetic stand-ins
for the 24 x 3 manifest entries, hashes them, and evaluates the fixed analysis
contract.

For each of 10,000 `PCG64`-compatible fixed-seed bootstrap draws, 24 labelled
run slots are sampled with replacement. For target slot `j`, eligible ordered
donor-slot pairs `(k,l)` satisfy `k != l`, `i_k != i_j`, `i_l != i_j`, and
`i_k != i_l`. Every target copy is excluded, same-ID donor copies cannot pair,
and all eligible ordered pairs have equal weight. Missing two distinct donors,
an invalid normalization, a censored crossing, or a constant rank vector is a
retained undefined draw and a PASS failure.

The decisive pairing null uses 20,000 fixed-seed uniform full permutations of
the 24 return labels. Fixed points are permitted. Its one-sided value uses the
midrank statistic and `>=` comparison. A derangement diagnostic is not emitted
by this preflight and is not part of any decision.

The synthetic preflight is eligible only if all fixtures pass, both complete
runs are byte-identical, all prescribed artifacts exist, and the one-process
wall time is below 30 minutes.
