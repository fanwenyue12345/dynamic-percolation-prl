#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$ROOT/build"
for pass in 1 2 3; do
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory="$ROOT/build" "$ROOT/main.tex" > "$ROOT/build/pdflatex_${pass}.log"
done
cp "$ROOT/build/main.pdf" "$ROOT/theory_first_draft.pdf"
echo "Built: $ROOT/theory_first_draft.pdf"
