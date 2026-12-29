"""Compare required IDs with an independent inventory, ignoring order."""

import argparse
import json
from pathlib import Path


def read_ids(path, label):
    values = set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.strip() != line or not line.isprintable():
            raise ValueError(f"{label} line {number}: expected one printable ID")
        if line in values:
            raise ValueError(f"{label} line {number}: duplicate ID")
        values.add(line)
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path)
    parser.add_argument("observed", type=Path)
    args = parser.parse_args()
    try:
        if not args.expected.is_file() or not args.observed.is_file():
            parser.error("two inventory files are required")
        if args.expected.samefile(args.observed):
            parser.error("use separate inventories")
        expected = read_ids(args.expected, "expected")
        observed = read_ids(args.observed, "observed")
    except (OSError, UnicodeError):
        parser.error("cannot read both inventories as UTF-8")
    except ValueError as error:
        parser.error(str(error))
    if not expected:
        parser.error("expected inventory is empty")
    print(json.dumps({
        "expected": len(expected),
        "observed": len(observed),
        "missing": sorted(expected - observed),
        "unexpected": sorted(observed - expected),
    }))
    return int(expected != observed)


if __name__ == "__main__":
    raise SystemExit(main())
