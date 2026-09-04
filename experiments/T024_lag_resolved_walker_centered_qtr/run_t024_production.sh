#!/usr/bin/env bash
set -euo pipefail

if [ "${1:-}" != "--execute-authorized-t024-production" ]; then
  echo "refusing production: pass the exact reviewer-authorized token" >&2
  exit 2
fi

task_dir="experiments/T024_lag_resolved_walker_centered_qtr"
work_dir="$task_dir/work"
raw_root="$task_dir/data/production_raw"
archive="$task_dir/data/t024_production_raw.tar.gz"
provenance="$task_dir/PRODUCTION_PROVENANCE.json"
binary="$work_dir/t024_dynamic_pbc"

for target in "$raw_root" "$archive" "$provenance"; do
  if [ -e "$target" ]; then
    echo "refusing to overwrite frozen production target: $target" >&2
    exit 1
  fi
done

mkdir -p "$work_dir" "$raw_root"
source_id=$(git rev-parse HEAD)
g++ -std=c++11 -O2 -Wall -Wextra -pedantic -DD001_SOURCE_CODE_ID=\"$source_id\" \
  simulation/dynamic_pbc/main_localmc_pbc_t002.cpp -o "$binary"

for entry in "p030 0.30" "p045 0.45"; do
  set -- $entry
  label=$1
  occupancy=$2
  for run_id in 101 102 103 104 105 106 107 108 109 110 111 112; do
    output="$raw_root/dynamic_${label}_id${run_id}"
    "$binary" --m 100 --p "$occupancy" --tau 50 --gamma 1 --run "$run_id" --max-time 1536 \
      --n-particles 64 --runs-dir "$output/legacy" --no-emsd \
      --record-start 513 --record-length 1024 --record-walkers 64 --record-stride 1 \
      --trajectory-output "$output" --record-fixed-origin-masks
  done
  for run_id in 201 202 203 204 205 206; do
    output="$raw_root/frozen_${label}_id${run_id}"
    "$binary" --m 100 --p "$occupancy" --tau 50 --gamma 1 --run "$run_id" --max-time 1536 \
      --n-particles 64 --runs-dir "$output/legacy" --no-emsd --static \
      --record-start 513 --record-length 1024 --record-walkers 64 --record-stride 1 \
      --trajectory-output "$output"
  done
done

python3 "$task_dir/validate_t024_production.py" "$raw_root" --archive "$archive" --output "$provenance"
