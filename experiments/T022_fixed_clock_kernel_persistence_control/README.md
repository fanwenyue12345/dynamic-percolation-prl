# T022 fixed-clock kernel-persistence transport-release control

## Scientific question and hypothesis

At fixed `tau_bond=50`, does the independently measured fixed-probe local transition-kernel persistence predict the matched frozen-to-dynamic finite transport release across the sole authorized `p={0.30,0.45}` control?

## Frozen production method and parameters

The production specification is frozen in `PREREGISTRATION.md`: four conditions (static/dynamic at each occupancy), eight run IDs each, `M=100`, `gamma=1`, 64 walkers, 100 probes, burn-in 512, record length 1024, and horizon 256. This packet does not alter those criteria.

## Source provenance and static control

`SOURCE_PROVENANCE.json` pins the historical T003 commit and SHA-256 hashes. `t022_probe_runner.cpp` preserves the historical dynamic sequence; `--static` is the isolated renewal-skipping branch documented in `STATIC_BRANCH_DIFF.md`. `t022_raw_reducer.cpp` is byte-identical to the historical reducer. The raw format remains probe masks, velocity records, and metadata.

## Excluded preflight reproduction

Run `bash experiments/T022_fixed_clock_kernel_persistence_control/run_preflight.sh`. It executes exactly two run-ID-0 cases at `p=0.30` (one dynamic, one static), validates only raw schema and provenance, and writes `preflight_report.json`. Raw files are ignored under `data/preflight_excluded/`; they are explicitly not production data. The script performs no reduction, bootstrap, comparison, or scientific analysis.

## Outputs, interpretation, and limitations

`preflight_report.json` records only wall/CPU cost, binary/raw SHA-256 hashes, and schema validation. It cannot support a scientific comparison or production criterion. Production remains unlaunched until the measured four-condition extrapolation is assessed against the configured cost limit.
