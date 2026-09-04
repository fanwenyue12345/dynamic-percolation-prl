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
