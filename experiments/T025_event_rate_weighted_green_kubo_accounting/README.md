# T025 — Event-Rate-Weighted Green--Kubo Accounting

T025 tests whether the T023 changed-mask event rate times its development-only conditional return-memory release accounts for held-out dynamic-minus-frozen finite-horizon Green--Kubo and direct-MSD release.

`PREREGISTRATION.md` freezes the estimator; `STAGE_A_AUDIT.md` records packet eligibility.

## Authorised raw-only collection

The reviewer authorised only the frozen prospective packet: dynamic development
IDs 301--306, dynamic held-out IDs 307--312, and static-reference IDs 401--406
at each of `p=0.30,0.45`, with `M=100`, `gamma=1`, `tau_bond=50`, 64 walkers,
512 burn-in steps, and 1024 recorded steps. `collect_t025_raw_packet.py`
compiles the already validated passive T023 recorder, writes the unmodified
dynamic event schema plus velocity records (velocity-only for static records),
then hashes and archives bytes without parsing any trajectory payload. It does
not invoke a reducer, compute a prediction, or access held-out transport.

Reproduce the collection after the recorder/invariance suite has passed:

```bash
bash simulation/dynamic_pbc/tests/run_tests.sh
python3 experiments/T025_event_rate_weighted_green_kubo_accounting/collect_t025_raw_packet.py \
  --execute-authorized-t025-raw-collection
```

The collector refuses to overwrite `data/prospective_raw/`,
`data/t025_prospective_raw.tar.gz`, or `PROSPECTIVE_PACKET_PROVENANCE.json`.
The uncompressed raw directory is ignored; the archive and hash provenance are
the immutable packet submitted for later, access-controlled analysis.
