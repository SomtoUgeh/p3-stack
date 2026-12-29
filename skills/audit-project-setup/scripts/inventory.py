"""Compare required IDs with an independent inventory, ignoring order."""

import argparse
from collections import Counter
import json
from pathlib import Path


def rows(path, label, width):
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            fields = tuple(line.rstrip("\n").split("\t"))
            if len(fields) != width or any(
                not v or v.strip() != v or not v.isprintable() for v in fields
            ):
                raise ValueError(f"{label} line {number}: expected {width} nonempty fields")
            yield fields


def distinct(path, label, width=1):
    keys = set()
    for fields in rows(path, label, width):
        key = fields[0] if width == 1 else fields
        if key in keys:
            raise ValueError(f"{label}: duplicate ID")
        keys.add(key)
    return keys


def compare(expected, observed):
    return {
        "expected": len(expected),
        "observed": len(observed),
        "missing": sorted(expected - observed),
        "unexpected": sorted(observed - expected),
    }


def events(required, receipts):
    expected = distinct(required, "expected", 5)
    counts = {}
    for row in rows(receipts, "observed", 6):
        key, count = row[:-1], row[-1]
        if key in counts or not count.isascii() or not count.isdecimal():
            raise ValueError("use one nonnegative count per app, event, build, source and run")
        counts[key] = int(count)
    return {
        **compare(expected, {key for key, count in counts.items() if count}),
        "arrivals": sum(counts.values()),
        "repeated": sorted(key for key, count in counts.items() if count > 1),
    }


def alerts(required, receipts):
    expected = distinct(required, "expected", 3)
    if len({key[:2] for key in expected}) != len(expected):
        raise ValueError("give each signal and occurrence one intended owner")
    delivered, handled, reconciled = Counter(), Counter(), Counter()
    stages = {"delivered": delivered, "handled": handled, "reconciled": reconciled}
    for row in rows(receipts, "observed", 4):
        key, stage = row[:-1], row[-1]
        if stage not in stages:
            raise ValueError("expected delivered, handled or reconciled")
        stages[stage][key] += 1

    actions = handled + reconciled
    matched = {key for key in delivered if handled[key] == 1 and not reconciled[key]}
    return {
        **compare(expected, matched),
        "unexpected": sorted((delivered.keys() | actions.keys()) - expected),
        "deliveries": sum(delivered.values()),
        "no_delivery": sorted(expected - delivered.keys()),
        "no_decision": sorted(expected - actions.keys()),
        "reconciled": sorted(reconciled),
        "duplicate_actions": sorted(key for key, count in actions.items() if count > 1),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--events", action="store_true", help="compare scoped event counts (TSV)")
    mode.add_argument("--alerts", action="store_true", help="match deliveries to owner actions (TSV)")
    parser.add_argument("--one-arrival", action="store_true", help="fail on repeated arrivals with --events")
    parser.add_argument("expected", type=Path)
    parser.add_argument("observed", type=Path)
    args = parser.parse_args()
    if args.one_arrival and not args.events:
        parser.error("--one-arrival requires --events")
    try:
        if not args.expected.is_file() or not args.observed.is_file():
            parser.error("two inventory files are required")
        if args.expected.samefile(args.observed):
            parser.error("use separate inventories")
        if args.events:
            result = events(args.expected, args.observed)
        elif args.alerts:
            result = alerts(args.expected, args.observed)
        else:
            result = compare(distinct(args.expected, "expected"), distinct(args.observed, "observed"))
    except (OSError, UnicodeError):
        parser.error("cannot read both inventories as UTF-8")
    except ValueError as error:
        parser.error(str(error))
    if not result["expected"] and not args.alerts:
        parser.error("expected inventory is empty")
    print(json.dumps(result))
    if not result["expected"] or result["missing"] or result["unexpected"]:
        return 1
    return 1 if args.one_arrival and result["repeated"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
