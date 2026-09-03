#!/bin/sh
set -eu
python3 experiments/T021_parity_resolved_transfer_falsification/scripts/render_figure.py
base=experiments/T021_parity_resolved_transfer_falsification/figures/heldout_validation
sips -s format png "$base.svg" --out "$base.png"
sips -s format pdf "$base.svg" --out "$base.pdf"
