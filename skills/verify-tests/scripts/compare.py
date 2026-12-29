"""Compare two focused JUnit reports against a predicted assertion failure."""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def check(path, args, broken):
    source = path.read_text(encoding="utf-8")
    if "<!DOCTYPE" in source:
        raise ValueError("unsupported document type")
    node = ET.fromstring(source)
    counts = {"tests": "1", "failures": "1" if broken else "0", "errors": "0"}
    for tag in ("testsuites", "testsuite"):
        if node.tag != tag:
            if tag == "testsuites":
                continue
            return "expected a JUnit testsuite"
        if any(node.get(key) != want for key, want in counts.items()):
            return "unexpected suite counts"
        if any(node.get(key, "0") != "0" for key in ("skipped", "disabled", "pending")):
            return "suite contains unexecuted tests"
        if len(node) != 1:
            return "expected one focused suite or case"
        node = node[0]

    if node.tag != "testcase" or node.get("name") != args.case or node.get("classname") != args.class_name:
        return "expected the named test exactly once"
    if node.attrib.keys() - {"classname", "name", "time", "file", "line"}:
        return "unsupported test attributes"
    if not broken:
        if len(node) or (node.text or "").strip():
            return "test did not pass cleanly"
        return None
    if len(node) != 1 or node[0].tag != "failure" or node[0].get("type") != "AssertionError":
        return "missing the intended assertion failure"
    if len(node[0]) or node[0].get("message") != args.message:
        return "assertion message differs from the prediction"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("broken", type=Path)
    parser.add_argument("fixed", type=Path)
    parser.add_argument("--class-name", required=True)
    parser.add_argument("--case", required=True)
    parser.add_argument("--message", required=True)
    args = parser.parse_args()
    if not all(value.strip() for value in (args.class_name, args.case, args.message)):
        parser.error("class, case and failure message must be nonempty")
    for label, path in (("broken", args.broken), ("fixed", args.fixed)):
        try:
            if not path.is_file():
                parser.error(f"missing {label} report file")
            reason = check(path, args, label == "broken")
        except (OSError, ValueError, ET.ParseError):
            parser.error(f"cannot read {label} report as supported UTF-8 XML")
        if reason:
            print(f"{label}: {reason}", file=sys.stderr)
            return 1
    print("Reports match the predicted assertion failure and clean pass.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
