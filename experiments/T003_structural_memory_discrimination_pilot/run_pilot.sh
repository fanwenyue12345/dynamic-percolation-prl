#!/usr/bin/env bash
# Reproduce the frozen T003 pilot without overwriting its raw trajectories.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
TASK_DIR="$ROOT/experiments/T003_structural_memory_discrimination_pilot"
SOURCE_ID="6b4c7e050b01d8db95494e5811b66d2ad87b8414"
RUNNER="$TASK_DIR/bin/t003_probe_runner"
REDUCER="$TASK_DIR/bin/t003_raw_reducer"

git -C "$ROOT" merge-base --is-ancestor "$SOURCE_ID" HEAD
mkdir -p "$TASK_DIR/bin" "$TASK_DIR/data/raw" "$TASK_DIR/data/processed/per_run" "$TASK_DIR/data/processed/reduced" "$TASK_DIR/tables"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic "-DT003_SOURCE_COMMIT=\"$SOURCE_ID\"" \
  "$TASK_DIR/t003_probe_runner.cpp" -o "$RUNNER"
g++ -std=c++11 -O3 -Wall -Wextra -pedantic "$TASK_DIR/t003_raw_reducer.cpp" -o "$REDUCER"

for condition in tau10 tau50 tau100; do
  case "$condition" in
    tau10) tau=10 ;;
    tau50) tau=50 ;;
    tau100) tau=100 ;;
  esac
  for run_id in 1 2 3 4 5 6 7 8; do
    "$RUNNER" --output "$TASK_DIR/data/raw/$condition/run$(printf '%02d' "$run_id")" \
      --m 100 --p 0.38 --tau "$tau" --gamma 1 --run "$run_id" --burn-in 512 \
      --record-length 1024 --n-walkers 64 --probe-spacing 10 --seed-base 7
  done
done

for condition in tau10 tau50 tau100; do
  "$REDUCER" "$TASK_DIR/data/raw/$condition" "$TASK_DIR/data/processed/reduced/$condition.csv" 8 1024 100 512
done
python3 "$TASK_DIR/aggregate_t003.py" "$TASK_DIR"
