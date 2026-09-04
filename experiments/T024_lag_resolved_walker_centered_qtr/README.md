# T024 — Lag-resolved walker-centred \(Q_{\rm tr}\)

This directory contains the reviewer-frozen preregistration, passive
fixed-origin recorder contract, structural-only reducer, response/score
contracts, and the excluded technical-preflight protocol. It contains no T024
production run, structural result, correlation result, MSD result, score, or
scientific outcome.

`PREREGISTRATION.md` is the authoritative frozen protocol. The Stage-A proposal
is retained as historical context. `run_t024_preflight.sh` is refusal-gated and
may create exactly one excluded technical record per prescribed ID; it must not
be repurposed for reduction or production.

The one authorised preflight reproduction command is:

```bash
bash experiments/T024_lag_resolved_walker_centered_qtr/run_t024_preflight.sh
```

It is deliberately non-repeatable in one checkout: rerunning it refuses rather
than overwriting the excluded records. Production remains unauthorised.

`PREFLIGHT_INVALIDATION.md` records why the already-created excluded records
remain schema/hash provenance only after the recorder-phase correction. They
must not be rerun, replaced, structurally reduced, or used as a valid
post-renewal preflight.

## Authorised blinded production collection

`run_t024_production.sh` is the sole refusal-gated collector for the frozen
36-record packet. It creates only the preregistered dynamic IDs 101--112 and
frozen-reference IDs 201--206 at each occupancy, then validates metadata,
payload byte counts, and SHA-256 digests before producing a deterministic raw
archive and `PRODUCTION_PROVENANCE.json`. It does not call a reducer or parse a
response outcome.

The authorised command is:

```bash
bash experiments/T024_lag_resolved_walker_centered_qtr/run_t024_production.sh \
  --execute-authorized-t024-production
```

The runner refuses a missing/wrong token and refuses to overwrite any existing
raw packet, archive, or provenance manifest. Do not use it to rerun the four
excluded preflight records or to produce any additional data.

The completed blinded packet is durably archived at
`data/t024_production_raw.tar.gz` with SHA-256
`10cdf7fc94feca7b696eb5f141193ac5d0bdadb243bdb76ac86740aae6911fbc`.
The archive contains the 36 record directories directly; the tracked
`PRODUCTION_PROVENANCE.json` records the SHA-256 and byte count of each of its
132 raw payload files. Neither artifact contains a structural reduction or a
response outcome.

To reproduce the raw-packet provenance check without unblinding it:

```bash
task_dir=experiments/T024_lag_resolved_walker_centered_qtr
replay_dir=$(mktemp -d)
mkdir "$replay_dir/production_raw"
tar -xzf "$task_dir/data/t024_production_raw.tar.gz" -C "$replay_dir/production_raw"
python3 "$task_dir/validate_t024_production.py" "$replay_dir/production_raw" \
  --archive "$replay_dir/t024_production_raw.replayed.tar.gz" \
  --output "$replay_dir/PRODUCTION_PROVENANCE.json"
shasum -a 256 "$task_dir/data/t024_production_raw.tar.gz" \
  "$replay_dir/t024_production_raw.replayed.tar.gz"
```

Both printed archive hashes must equal the SHA-256 above. The replay command is
limited to metadata, byte-count, and SHA-256 validation; it must not be
followed by any reducer or response inspection until independent review
authorises unblinding.

## Authorised one-shot held-out reduction

After independent provenance authorisation, the sole reduction entry point is
`reduce_t024_heldout.py`. Before it extracts any response payload, the wrapper
requires the frozen archive byte count/SHA-256 and the tracked production
provenance byte count/SHA-256 to match their immutable values. It then extracts,
hash-checks, and reduces only dynamic IDs 107--112 and frozen-reference IDs
201--206 at each occupancy. Dynamic development IDs 101--106 are not an
allowlisted record and must not be extracted, decoded, or reduced.

The wrapper refuses a missing authorisation flag and refuses if either result
output already exists, thereby preventing a second reduction in the same
checkout. Its fixed command is:

```bash
python3 experiments/T024_lag_resolved_walker_centered_qtr/reduce_t024_heldout.py \
  --execute-authorized-t024-heldout-reduction
```

It writes only the preregistered run-level structural/correlation/MSD
quantities, frozen bootstrap score, disposition, and reduction provenance to
`results/`. It reuses `reduce_t024_structural.py`, the validated velocity-only
finite-horizon functions from T023, and `response_score_contracts.py` without
changing those definitions.
