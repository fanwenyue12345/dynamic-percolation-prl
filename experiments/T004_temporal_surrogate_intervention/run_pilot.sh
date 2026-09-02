#!/usr/bin/env bash
# Reproduce frozen T004 without overwriting any existing raw paired history.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
TASK_DIR="$ROOT/experiments/T004_temporal_surrogate_intervention"
SOURCE_ID="6b4c7e050b01d8db95494e5811b66d2ad87b8414"
RECORDER_COMMIT="8359f1770264e5719bd5b17a6c3a5e3e3e3a08e5"
CONFIG_COMMIT="f5bebb307f88cac71daf53c1e7d1808c7e9ea7c3"
RUNNER="$TASK_DIR/bin/t004_surrogate_runner"
REDUCER="$TASK_DIR/bin/t004_raw_reducer"

git -C "$ROOT" merge-base --is-ancestor "$SOURCE_ID" HEAD
git -C "$ROOT" diff --quiet "$RECORDER_COMMIT" -- "$TASK_DIR/t004_surrogate_runner.cpp"
git -C "$ROOT" diff --quiet "$CONFIG_COMMIT" -- "$TASK_DIR/config.json"
mkdir -p "$TASK_DIR/bin" "$TASK_DIR/data/raw/tau100" "$TASK_DIR/data/processed/reduced" "$TASK_DIR/tables"
g++ -std=c++17 -O2 -Wall -Wextra -pedantic "-DT004_SOURCE_COMMIT=\"$SOURCE_ID\"" \
  "$TASK_DIR/t004_surrogate_runner.cpp" -o "$RUNNER"
g++ -std=c++17 -O3 -Wall -Wextra -pedantic "$TASK_DIR/t004_raw_reducer.cpp" -o "$REDUCER"

for run_id in 1 2 3 4 5 6 7 8; do
  raw="$TASK_DIR/data/raw/tau100/run$(printf '%02d' "$run_id")"
  if [[ ! -e "$raw" ]]; then
    "$RUNNER" --output "$raw" --run "$run_id" --seed-base 7
  fi
done

"$REDUCER" "$TASK_DIR/data/raw/tau100" "$TASK_DIR/data/processed/reduced/tau100.csv" 8 1024 100 64 10 512
python3 "$TASK_DIR/aggregate_t004.py" "$TASK_DIR"
