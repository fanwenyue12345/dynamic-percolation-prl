# T004 paired temporal-surrogate intervention — preregistration

## Scientific question

At fixed renewal time `tau_bond=100`, is the temporal ordering of otherwise
identical full bond-network frames necessary for the fixed-probe memory and
parity-resolved return-memory persistence observed in T003?

## Frozen intervention

For each of eight run IDs, generate a post-burn-in sequence of 1,024 complete
periodic bond frames at `M=100`, `p=0.38`, and `gamma=1`.  The chronological
arm moves walkers through the frames in their generated order.  The surrogate
arm moves cloned walkers through a deterministic seeded Fisher--Yates
derangement of exactly the same frames.  Each arm therefore sees each spatial
configuration exactly once.  Both arms start from the same positions and use
the same pre-generated uniform movement decisions, one per walker per frame.

The raw runner writes the frame sequence, permutation, both velocity records,
and metadata before reduction.  It refuses to overwrite an existing raw run.

## Analysis

T003's degree-normalized, five-component probe kernel; all-distinct-run null;
parity-separated smoothed return envelopes; persistence rules; and
right-censoring are reused without modification.  The outer unit is the paired
run ID.  Every one of 2,000 bootstrap draws uses the same run-ID
multiplicities in chronological and surrogate arms, and recomputes each arm's
cross-run structural null.

## Pre-registered signature

The temporal-necessity signature is reported only when (i) chronological
structural decay is uncensored and the surrogate has `t_struct=1`; (ii)
surrogate structural decay is lower in at least 0.80 of paired bootstrap draws;
and (iii) both parity-resolved surrogate return times are lower jointly in at
least 0.80 of paired bootstrap draws.  All observed times and censoring are
reported regardless of this outcome.

This nonphysical temporal surrogate is evidence only about temporal structural
persistence under this intervention.  It does not establish a complete causal
mechanism, escape, topology change, or asymptotic diffusion.

## Raw data boundary and reproduction

Raw files in `data/raw/` are ignored by Git.  Versioned provenance records
their SHA-256 values, dimensions, seeds, and source identity; byte-level audit
requires delivery of the raw directories.  After the preregistration commit,
reproduce with:

```bash
bash experiments/T004_temporal_surrogate_intervention/run_pilot.sh
python3 -m unittest experiments/T004_temporal_surrogate_intervention/tests/test_t004_analysis.py -v
```

The script creates an absent raw run directory but never overwrites one.  It
then regenerates the versioned reduced CSV, arm-specific provenance,
condition curves, paired bootstrap table, decay summary, and preregistered
outcome.  The run-01 smoke raw directory from the earlier recorder milestone
was not present in this checkout because raw data are ignored; run 01 was
therefore regenerated before the eight-run reduction.  There is no retained
prior raw checksum here for a byte-for-byte comparison to that smoke record.
The aggregator rejects a changed recorder source or configuration by their
frozen commit and SHA-256 identities; provenance records the exact compile
command and raw byte layout.  The C++ standard library's seeded `std::shuffle`
mapping is not guaranteed to be byte-identical across different standard
library implementations, so external raw-byte reproduction remains scoped to
the stated raw-data boundary even with the pinned source and seeds.

## Completed frozen outcome

The completed run retained all 2,000 paired run-ID bootstrap draws and had no
observed or bootstrap decay-time censoring.  The observed decay times are:

| arm | `t_struct` | `t_ret,even` | `t_ret,odd` |
|---|---:|---:|---:|
| chronological | 83 | 40 | 17 |
| time-permuted surrogate | 1 | 6 | 3 |

The surrogate structural-decrease fraction and joint two-parity return-decrease
fraction are both `1.000000`, exceeding the preregistered `0.800` thresholds;
the output records `accepted=true`.  Under this nonphysical intervention, this
is evidence for the stated temporal-necessity signature only.  It does not
establish a complete causal mechanism, escape, topology change, or asymptotic
diffusion.

## Versioned outputs

- `data/processed/reduced/tau100.csv`: all arm/run/lag structural products and
  velocity correlations.
- `data/processed/provenance.json`: seeds, metadata hashes, common-frame and
  permutation hashes, and separate chronological/surrogate velocity hashes.
- `tables/condition_curves.csv`, `tables/paired_bootstrap.csv`,
  `tables/decay_summary.csv`, and `tables/preregistered_outcome.txt`: complete
  numerical result, uncertainty draws, censoring, and acceptance outcome.
