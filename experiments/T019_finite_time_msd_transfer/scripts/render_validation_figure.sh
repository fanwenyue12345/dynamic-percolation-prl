#!/bin/sh
# Raster/vector conversion for the dependency-free SVG created by the T019 analysis.
set -eu
base="experiments/T019_finite_time_msd_transfer/figures/heldout_msd_transfer"
sips -s format png "$base.svg" --out "$base.png"
sips -s format pdf "$base.svg" --out "$base.pdf"
