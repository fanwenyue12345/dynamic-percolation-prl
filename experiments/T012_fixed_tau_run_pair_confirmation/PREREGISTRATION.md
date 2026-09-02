# T012 synthetic-only preflight contract

The input universe is generated deterministic fixtures only. The runner has no
command-line option for a physical input path. It writes synthetic stand-ins
for the 24 x 3 manifest entries, hashes them, and evaluates the fixed analysis
contract.

The donor null is an ordered kernel `K(left_id, right_id)`, stored as sparse
synthetic pair curves (an absent pair is exactly zero). For every target raw
ID, the baseline is the equal-weight mean over eligible labelled ordered slot
pairs. Grouping identical ordered raw-ID pairs is only an algebraic speedup:
its weight is the product of the two slot multiplicities, so it preserves both
directionality and duplicate-slot multiplicity exactly.

For each of 10,000 PCG-XSL-RR 128/64 fixed-seed bootstrap draws, 24 labelled
run slots are sampled with replacement. For target slot `j`, eligible ordered
donor-slot pairs `(k,l)` satisfy `k != l`, `i_k != i_j`, `i_l != i_j`, and
`i_k != i_l`. Every target copy is excluded, same-ID donor copies cannot pair,
and all eligible ordered pairs have equal weight. Missing two distinct donors,
an invalid normalization, a censored crossing, or a constant rank vector is a
retained undefined draw and a PASS failure.

The source freezes the canonical PCG-XSL-RR output permutation, the fixed
setseq increment `0x5851f42d4c957f2d14057b7ef767814f`, seeds `12011`
(bootstrap) and `12012` (permutation), unbiased integer sampling,
Fisher--Yates slot ordering, and serialization format before any physical run.

The decisive pairing null uses 20,000 fixed-seed uniform full permutations of
the 24 return labels. Fixed points are permitted. Its one-sided value uses the
midrank statistic and `>=` comparison. A derangement diagnostic is not emitted
by this preflight and is not part of any decision.

The synthetic preflight is eligible only if all fixtures pass, both complete
runs are byte-identical, all prescribed artifacts exist, and the one-process
wall time is below 30 minutes.
