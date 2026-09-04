#!/usr/bin/env bash
set -euo pipefail

task_dir="experiments/T023_walker_centered_structural_renewal_return_memory"
work_dir="$task_dir/work"
raw_root="$task_dir/data/preflight_excluded"
binary="$work_dir/t023_dynamic_pbc"
source_id=$(git rev-parse HEAD)

mkdir -p "$work_dir"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic -DD001_SOURCE_CODE_ID=\"$source_id\" \
  simulation/dynamic_pbc/main_localmc_pbc_t002.cpp -o "$binary"

for entry in "p030 0.30" "p045 0.45"; do
  set -- $entry
  label=$1
  occupancy=$2
  output="$raw_root/${label}_run0"
  if [ -e "$output" ]; then
    echo "refusing to overwrite excluded preflight record: $output" >&2
    exit 1
  fi
  "$binary" --m 100 --p "$occupancy" --tau 50 --gamma 1 --run 0 --max-time 1536 \
    --n-particles 64 --runs-dir "$output/legacy" --no-emsd \
    --record-start 513 --record-length 1024 --record-walkers 64 --record-stride 1 \
    --trajectory-output "$output" --record-events
done

python3 "$task_dir/validate_t023_preflight.py"
