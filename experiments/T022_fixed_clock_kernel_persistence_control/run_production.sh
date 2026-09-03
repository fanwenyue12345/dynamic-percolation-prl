#!/usr/bin/env bash
# Execute the sole frozen T022 packet once, then reduce it deterministically.
set -euo pipefail

task="experiments/T022_fixed_clock_kernel_persistence_control"
raw_root="$task/data/production_raw"

if [[ -e "$raw_root" ]]; then
    echo "refusing to reuse or overwrite production raw directory: $raw_root" >&2
    exit 1
fi

mkdir -p "$task/bin" "$raw_root" "$task/work"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic -DT003_SOURCE_COMMIT=\"d5de2c5\" "$task/t022_probe_runner.cpp" -o "$task/bin/t022_probe_runner"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic "$task/t022_raw_reducer.cpp" -o "$task/bin/t022_raw_reducer"

for p_and_label in "0.30 p030" "0.45 p045"; do
    read -r p label <<< "$p_and_label"
    for mode in static dynamic; do
        for run_id in {1..8}; do
            output="$raw_root/${label}_${mode}/run$(printf '%02d' "$run_id")"
            arguments=(--output "$output" --m 100 --p "$p" --tau 50 --gamma 1 --run "$run_id" --burn-in 512 --record-length 1024 --n-walkers 64 --probe-spacing 10 --seed-base 7)
            if [[ "$mode" == "static" ]]; then
                arguments+=(--static)
            fi
            "$task/bin/t022_probe_runner" "${arguments[@]}"
        done
    done
done

python3 "$task/reduce_t022.py" "$task"
