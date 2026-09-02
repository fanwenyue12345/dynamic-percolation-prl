#!/usr/bin/env python3
"""Safe launcher for the T012 simulator-side raw-artifact producer."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys


PACKAGE = pathlib.Path(__file__).resolve().parents[1]
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))

from scripts.t012_raw_producer import (
    DEFAULT_HORIZON, production_configuration, write_physical_raw_batch,
    write_synthetic_raw_fixture,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-production-configuration", action="store_true")
    parser.add_argument("--write-synthetic-fixture", type=pathlib.Path)
    parser.add_argument("--execute-physical", action="store_true")
    parser.add_argument("--output", type=pathlib.Path)
    parser.add_argument("--horizon", type=int, default=DEFAULT_HORIZON)
    arguments = parser.parse_args()
    if arguments.print_production_configuration or not any((arguments.write_synthetic_fixture, arguments.execute_physical)):
        print(json.dumps(production_configuration(), indent=2, sort_keys=True))
        return 0
    if arguments.write_synthetic_fixture:
        manifest = write_synthetic_raw_fixture(arguments.write_synthetic_fixture)
        print(manifest)
        return 0
    if not arguments.output:
        parser.error("--execute-physical requires --output")
    manifest = write_physical_raw_batch(arguments.output, arguments.horizon)
    print(manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
