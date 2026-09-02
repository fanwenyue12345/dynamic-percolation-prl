#!/usr/bin/env bash
# Execute the preregistered T004 density control without overwriting raw records.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
TASK_DIR="$ROOT/experiments/T004_fixed_tau_density_control"
SOURCE_ID="6b4c7e050b01d8db95494e5811b66d2ad87b8414"
REFERENCE_RAW="${T003_TAU50_RAW_DIR:?Set T003_TAU50_RAW_DIR to the retained T003 tau50 raw directory.}"
RUNNER="$TASK_DIR/bin/t003_probe_runner"
REDUCER="$TASK_DIR/bin/t003_raw_reducer"

git -C "$ROOT" merge-base --is-ancestor "$SOURCE_ID" HEAD
test -d "$REFERENCE_RAW"
mkdir -p "$TASK_DIR/bin" "$TASK_DIR/data/raw" "$TASK_DIR/data/processed/reduced" "$TASK_DIR/tables"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic "-DT003_SOURCE_COMMIT=\"$SOURCE_ID\"" "$TASK_DIR/t003_probe_runner.cpp" -o "$RUNNER"
g++ -std=c++11 -O3 -Wall -Wextra -pedantic "$TASK_DIR/t003_raw_reducer.cpp" -o "$REDUCER"

if [ ! -e "$TASK_DIR/data/raw/p038_reference" ]; then
  cp -a "$REFERENCE_RAW" "$TASK_DIR/data/raw/p038_reference"
fi

for condition in p032 p044; do
  case "$condition" in
    p032) density=0.32 ;;
    p044) density=0.44 ;;
  esac
  for run_id in 1 2 3 4 5 6 7 8; do
    "$RUNNER" --output "$TASK_DIR/data/raw/$condition/run$(printf '%02d' "$run_id")" \
      --m 100 --p "$density" --tau 50 --gamma 1 --run "$run_id" --burn-in 512 \
      --record-length 1024 --n-walkers 64 --probe-spacing 10 --seed-base 7
  done
done

for condition in p032 p038_reference p044; do
  "$REDUCER" "$TASK_DIR/data/raw/$condition" "$TASK_DIR/data/processed/reduced/$condition.csv" 8 1024 100 512
done
python3 "$TASK_DIR/aggregate_t004.py" "$TASK_DIR"
