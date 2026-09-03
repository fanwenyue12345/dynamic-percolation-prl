#!/usr/bin/env bash
# Exactly two excluded T022 preflights; no reduction, bootstrap, or comparison.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
TASK_DIR="$ROOT/experiments/T022_fixed_clock_kernel_persistence_control"
BIN_DIR="$TASK_DIR/bin"
RAW_DIR="$TASK_DIR/data/preflight_excluded"
RUNNER="$BIN_DIR/t022_probe_runner"

if [ -e "$RAW_DIR" ]; then
    echo "refusing to overwrite excluded preflight directory: $RAW_DIR" >&2
    exit 1
fi
mkdir -p "$BIN_DIR" "$RAW_DIR"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic '-DT003_SOURCE_COMMIT="d5de2c5"' \
    "$TASK_DIR/t022_probe_runner.cpp" -o "$RUNNER"

COMMON=(--m 100 --p 0.30 --tau 50 --gamma 1 --run 0 --burn-in 512 --record-length 1024 --n-walkers 64 --probe-spacing 10 --seed-base 7)
/usr/bin/time -p -o "$RAW_DIR/dynamic_time.txt" "$RUNNER" --output "$RAW_DIR/dynamic_run0" "${COMMON[@]}"
/usr/bin/time -p -o "$RAW_DIR/static_time.txt" "$RUNNER" --output "$RAW_DIR/static_run0" --static "${COMMON[@]}"
python3 "$TASK_DIR/validate_preflight.py" --root "$RAW_DIR" --binary "$RUNNER" --output "$TASK_DIR/preflight_report.json"
