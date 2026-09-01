#!/usr/bin/env bash
# Reproduce the immutable-source T002 stationary Green--Kubo pilot.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
TASK_DIR="$ROOT/experiments/T002_dynamic_green_kubo_pilot"
SOURCE_ID="b119684905ff497460881cca964a90167dbcfa82"
SIM_BINARY="$TASK_DIR/bin/localmc_pbc_t002"
ANALYZER="$TASK_DIR/bin/t002_stationary_analysis"
MAX_TIME=6144
RECORD_START=2049
RECORD_LENGTH=4096
MAX_LAG=256
FIT_FIRST=128
FIT_LAST=256

mkdir -p "$TASK_DIR/bin" "$TASK_DIR/data/raw" "$TASK_DIR/data/legacy" "$TASK_DIR/data/processed/per_run" "$TASK_DIR/logs"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic "-DD001_SOURCE_CODE_ID=\"$SOURCE_ID\"" "$ROOT/simulation/dynamic_pbc/main_localmc_pbc_t002.cpp" -o "$SIM_BINARY"
g++ -std=c++11 -O2 -Wall -Wextra -pedantic "$TASK_DIR/t002_stationary_analysis.cpp" -o "$ANALYZER"

printf 'condition\trun_id\tcommand\n' > "$TASK_DIR/logs/commands.tsv"
for condition in static dynamic_tau100 fast_tau10; do
  case "$condition" in
    static) tau=100; static_flag=(--static) ;;
    dynamic_tau100) tau=100; static_flag=() ;;
    fast_tau10) tau=10; static_flag=() ;;
  esac
  for run_id in 1 2 3 4 5 6 7 8; do
    run_tag=$(printf 'run%02d' "$run_id")
    trajectory="$TASK_DIR/data/raw/$condition/$run_tag"
    legacy="$TASK_DIR/data/legacy/$condition/$run_tag"
    if [ -e "$trajectory" ]; then
      if [ -f "$TASK_DIR/data/processed/per_run/${condition}_${run_tag}.csv" ] && [ -f "$TASK_DIR/data/processed/per_run/${condition}_${run_tag}_summary.csv" ]; then
        continue
      fi
      echo "Refusing to overwrite incomplete trajectory: $trajectory" >&2
      exit 1
    fi
    mkdir -p "$(dirname "$trajectory")" "$legacy"
    set +u
    command=("$SIM_BINARY" --m 100 --p 0.38 --tau "$tau" --gamma 1 --run "$run_id" --max-time "$MAX_TIME" --n-particles 64 --seed-base 7 --runs-dir "$legacy" --no-emsd --record-start "$RECORD_START" --record-length "$RECORD_LENGTH" --record-walkers 16 --record-stride 1 --trajectory-output "$trajectory" "${static_flag[@]}")
    set -u
    printf '%s\t%s\t' "$condition" "$run_id" >> "$TASK_DIR/logs/commands.tsv"
    printf '%q ' "${command[@]}" >> "$TASK_DIR/logs/commands.tsv"
    printf '\n' >> "$TASK_DIR/logs/commands.tsv"
    "${command[@]}" > "$TASK_DIR/logs/${condition}_${run_tag}.stdout" 2> "$TASK_DIR/logs/${condition}_${run_tag}.stderr"
    "$ANALYZER" "$trajectory" "$SOURCE_ID" "$MAX_LAG" "$FIT_FIRST" "$FIT_LAST" "$TASK_DIR/data/processed/per_run/${condition}_${run_tag}.csv" "$TASK_DIR/data/processed/per_run/${condition}_${run_tag}_summary.csv"
  done
done

python3 "$TASK_DIR/aggregate_t002.py" "$TASK_DIR"
