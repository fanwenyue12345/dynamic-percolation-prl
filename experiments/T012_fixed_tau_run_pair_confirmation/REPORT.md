# T012 synthetic preflight report

## Scientific question

Does the frozen fixed-condition run-pair association analysis execute
deterministically with the specified donor-aware bootstrap and full-permutation
reference, before any physical production data are permitted?

## Method

The sealed standard-library package accepts only explicit in-memory synthetic
run packets. It implements exact integer persistent crossings, tied midrank
Spearman correlations, the labelled-slot all-distinct donor rule with an
asymmetric ordered pair kernel `K(left_id,right_id)`, retained undefined
bootstrap failures, PCG-XSL-RR 128/64 sampling, and 20,000 full Fisher--Yates
permutations with fixed points allowed. It does not compile or execute a
simulator.

## Parameters and reproduction

- Pinned repository commit: `6b4c7e050b01d8db95494e5811b66d2ad87b8414`.
- Bootstrap: 10,000 draws, seed 12011.
- Permutations: 20,000 full permutations, seed 12012.
- Run: `experiments/T012_fixed_tau_run_pair_confirmation/run_synthetic_preflight.sh --clean`.
- Test: `python3 -m unittest discover -s experiments/T012_fixed_tau_run_pair_confirmation/tests -v`.

## Outputs

`preflight_artifacts/` contains the synthetic 72-entry manifest, source and
fixture hashes, estimator table, 10,000-draw bootstrap table,
20,000-draw permutation table, timing record, two full output trees, and
byte-identical rerun evidence.

## Preflight result

The corrected synthetic positive fixture passed all statistical gates in both
parities:
`rho_E=rho_O=1`, lower bootstrap bounds `=1`, and full-permutation
`p_E=p_O=1/20001`, with zero retained undefined draws. The two complete output
trees have 77 artifacts each and identical hashes. The recorded one-process
end-to-end time was 14.253524708 seconds, below 30 minutes. The corrected
contract suite has 14 tests, including the asymmetric duplicate-slot donor
kernel, single-ID and censored retained failures, anti-paired decision failure,
and fixed PCG-XSL-RR vector/full-permutation validity checks.

## Interpretation and limitation

**Preflight decision:** eligible for independent review of production
authorization; it is **not** authorization to run production. These are
algebraic synthetic fixtures and establish neither a physical association nor
causation, escape, topology change, transport, or diffusion.
