# T023 reproducibility

T023 is a frozen, two-occupancy production packet. Its sole scientific claim
and limits are in `PREREGISTRATION.md`, `PRODUCTION_RESULTS.json`, and
`PRODUCTION_PROVENANCE.json`. Do not use this directory to add a statistic,
parameter, rerun, or alternate analysis.

## Verified clean replay

The tracked archive has SHA-256
`bf4cced381610afadcf181db0a0dae1db188698ec14f940a99f7c93475d2a83d` and
contains the 16 record directories directly. The refusal-gated reducer accepts
only an input directory named `production_raw`, so extract into that exact
directory name before invoking it:

```bash
task_dir=experiments/T023_walker_centered_structural_renewal_return_memory
replay_dir=$(mktemp -d)
mkdir "$replay_dir/production_raw"
tar -xzf "$task_dir/data/t023_production_raw.tar.gz" -C "$replay_dir/production_raw"

python3 "$task_dir/reduce_t023.py" "$replay_dir/production_raw" \
  --output "$replay_dir/PRODUCTION_RESULTS.json" \
  --archive "$replay_dir/t023_production_raw.replayed.tar.gz" \
  --provenance "$replay_dir/PRODUCTION_PROVENANCE.json"

shasum -a 256 "$task_dir/data/t023_production_raw.tar.gz"
shasum -a 256 "$replay_dir/t023_production_raw.replayed.tar.gz"
cmp "$task_dir/PRODUCTION_RESULTS.json" "$replay_dir/PRODUCTION_RESULTS.json"
```

Both printed archive hashes must be the tracked SHA-256 above, and `cmp` must
exit successfully. The replay provenance records the temporary replay archive
path, so it is intentionally not byte-compared to the tracked provenance file.
Remove the temporary directory after inspection.
