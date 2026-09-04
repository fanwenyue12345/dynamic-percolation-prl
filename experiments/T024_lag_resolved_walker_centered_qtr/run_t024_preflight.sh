#!/usr/bin/env bash
set -euo pipefail

task_dir="experiments/T024_lag_resolved_walker_centered_qtr"
work_dir="$task_dir/work"
raw_root="$task_dir/data/preflight_excluded"
report="$task_dir/PREFLIGHT_REPORT.json"
binary="$work_dir/t024_dynamic_pbc"

if [ -e "$raw_root" ] || [ -e "$report" ]; then
  echo "refusing to overwrite the one permitted excluded T024 preflight" >&2
  exit 1
fi
mkdir -p "$work_dir" "$raw_root"
source_id=$(git rev-parse HEAD)
g++ -std=c++11 -O2 -Wall -Wextra -pedantic -DD001_SOURCE_CODE_ID=\"$source_id\" \
  simulation/dynamic_pbc/main_localmc_pbc_t002.cpp -o "$binary"

for entry in "p030 0.30" "p045 0.45"; do
  set -- $entry
  label=$1
  occupancy=$2
  dynamic="$raw_root/dynamic_${label}_id100"
  frozen="$raw_root/frozen_${label}_id200"
  "$binary" --m 100 --p "$occupancy" --tau 50 --gamma 1 --run 100 --max-time 1536 \
    --n-particles 64 --runs-dir "$dynamic/legacy" --no-emsd \
    --record-start 513 --record-length 1024 --record-walkers 64 --record-stride 1 \
    --trajectory-output "$dynamic" --record-fixed-origin-masks
  "$binary" --m 100 --p "$occupancy" --tau 50 --gamma 1 --run 200 --max-time 1536 \
    --n-particles 64 --runs-dir "$frozen/legacy" --no-emsd --static \
    --record-start 513 --record-length 1024 --record-walkers 64 --record-stride 1 \
    --trajectory-output "$frozen"
done
python3 "$task_dir/validate_t024_preflight.py"
