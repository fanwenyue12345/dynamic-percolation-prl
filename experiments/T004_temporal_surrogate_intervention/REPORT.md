# T004 paired temporal-surrogate intervention report

## Scientific question

At fixed `tau_bond=100`, is chronological temporal ordering of otherwise
identical complete bond frames necessary for the preregistered structural and
parity-resolved return-memory persistence measures?

## Frozen method and parameters

The recorder generated eight run-ID pairs at `M=100`, `p=0.38`, `gamma=1`,
64 walkers, 512 burn-in steps, and 1,024 recorded frames.  Each surrogate arm
uses its run's deterministic full-frame Fisher--Yates derangement, common
initial positions, and the same movement uniforms as its chronological pair.
The reducer retains all-origin fixed-probe kernel products for every ordered
run pair and arm, and all within-run velocity correlations.  The aggregator
uses 2,000 paired run-ID bootstrap draws, with common multiplicities across
arms and each arm's all-distinct-run null recomputed in every draw.

## Numerical outcome

| arm | `t_struct` | `t_ret,even` | `t_ret,odd` | bootstrap-censored draws |
|---|---:|---:|---:|---:|
| chronological | 83 | 40 | 17 | 0 / 0 / 0 |
| time-permuted surrogate | 1 | 6 | 3 | 0 / 0 / 0 |

The chronological structural time is uncensored, the surrogate structural
time is exactly one, and the paired structural and joint two-parity return
decrease fractions are both `1.000000` over 2,000 retained draws.  The frozen
output is therefore `accepted=true` for the temporal-necessity signature.

## Provenance, reproduction, and limitation

Run `bash experiments/T004_temporal_surrogate_intervention/run_pilot.sh` then
`python3 -m unittest experiments/T004_temporal_surrogate_intervention/tests/test_t004_analysis.py -v`.
The raw files are Git-ignored; `data/processed/provenance.json` records their
sizes, seeds, frozen recorder/config commits and SHA-256 identities,
common-frame/permutation hashes, and arm-specific velocity hashes.  Because
the earlier run-01 smoke directory was absent in this fresh checkout, run 01
was deterministically regenerated and no earlier raw bytes were available for
comparison.  In addition, seeded C++ `std::shuffle` does not promise the same
byte-level permutation across distinct standard-library implementations.  This
result is restricted to necessity of temporal persistence under the defined
nonphysical surrogate; it does not by itself establish a complete causal
mechanism or any escape, topology-change, or asymptotic-diffusion conclusion.
