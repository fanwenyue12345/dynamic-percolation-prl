#!/usr/bin/env bash
# The dynamic conditions use an empty optional-flag array under set -u.
set -euo pipefail
set +u
static_flag=()
command=(simulator "${static_flag[@]}")
set -u
[ "${#command[@]}" -eq 1 ]
