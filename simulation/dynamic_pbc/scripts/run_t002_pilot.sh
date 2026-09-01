#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
sim_dir="$(cd "$script_dir/.." && pwd)"
repo_dir="$(cd "$sim_dir/../.." && pwd)"
source "$sim_dir/configs/t002_pilot_m200_p038.env"

binary="$sim_dir/dynamic_pbc_t002"
raw_dir="$repo_dir/data/raw_dynamic_t002"
manifest="$repo_dir/experiments/D001_dynamic_simulator_instrumentation/outputs/manifests/PILOT_MANIFEST.csv"
metadata_dir="$repo_dir/experiments/D001_dynamic_simulator_instrumentation/outputs/manifests/pilot_metadata"

mkdir -p "$raw_dir"
g++ -std=c++17 -O2 -Wall -Wextra -pedantic "$sim_dir/main_localmc_pbc_t002.cpp" -o "$binary"

for condition in static:0 tau100:100 tau1000:1000 tau10000:10000; do
  label="${condition%%:*}"
  tau="${condition##*:}"
  "$binary" --m "$M" --p "$P" --tau "$tau" --gamma "$GAMMA" --run "$RUN_ID" \
    --max-time "$MAX_TIME" --n-particles "$N_PARTICLES" --no-emsd \
    --record-start "$RECORD_START" --record-length "$RECORD_LENGTH" \
    --record-walkers "$RECORD_WALKERS" --record-stride "$RECORD_STRIDE" \
    --trajectory-output "$raw_dir/D001_M${M}_p${P}_${label}_run${RUN_ID}.bin"
done

python3 "$script_dir/write_raw_manifest.py" --raw-dir "$raw_dir" --manifest "$manifest" --metadata-dir "$metadata_dir"
