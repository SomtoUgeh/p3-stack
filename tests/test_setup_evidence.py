"""Exercise the setup checks with small local reports from another directory."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
INVENTORY = SKILLS / "audit-project-setup/scripts/inventory.py"
COMPARE = SKILLS / "verify-tests/scripts/compare.py"


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)

    def invoke(self, script, args, files, expected):
        for name, contents in files.items():
            (self.directory / name).write_text(contents, encoding="utf-8")
        before = {p.name: p.read_bytes() for p in self.directory.iterdir()}
        run = subprocess.run(
            [sys.executable, str(script), *args], cwd=self.directory, capture_output=True, text=True
        )
        self.assertEqual(run.returncode, expected, run.stderr)
        self.assertNotIn("Traceback", run.stderr)
        self.assertEqual({p.name: p.read_bytes() for p in self.directory.iterdir()}, before)
        return run.stdout

    def inventory(self, expected, observed, code):
        output = self.invoke(INVENTORY, ["expected", "observed"],
                             {"expected": expected, "observed": observed}, code)
        if code == 2:
            self.assertEqual(output, "")
        else:
            return json.loads(output)

    def test_inventory_compares_identities_even_when_counts_match(self):
        result = self.inventory("web.save\napp.save\n", "app.save\napi.save\n", 1)
        self.assertEqual(result["missing"], ["web.save"])
        self.assertEqual(result["unexpected"], ["api.save"])
        self.assertEqual(self.inventory("web.save\n", "", 1)["missing"], ["web.save"])
        self.assertEqual(self.inventory("a\nb\n", "b\na", 0)["missing"], [])

    def test_bad_inventory_cannot_look_complete(self):
        for required, observed in [("", ""), ("a\na", "a"), ("a", "a\na"), ("a", "a\n\n"), (" a", "a")]:
            with self.subTest(required=required, observed=observed):
                self.inventory(required, observed, 2)
        self.assertEqual(self.invoke(INVENTORY, ["expected", "expected"],
                                     {"expected": "a", "observed": "a"}, 2), "")

    def receipts(self, mode, expected, observed, code):
        output = self.invoke(INVENTORY, [mode, "expected", "observed"],
                             {"expected": expected, "observed": observed}, code)
        if code == 2:
            self.assertEqual(output, "")
        else:
            return json.loads(output)

    def test_arrivals_belong_to_one_app_build_source_and_run(self):
        first = "phone\tsaved\tb7\thosted\twalk2"
        second = "web\tsaved\tb2\thosted\twalk2"
        expected = f"{first}\n{second}\n"
        observed = f"{second}\t1\n{first}\t3\n"
        result = self.receipts("--events", expected, observed, 0)
        self.assertEqual((result["observed"], result["arrivals"]), (2, 4))
        self.assertEqual(result["repeated"], [first.split("\t")])
        for field, other in [("phone", "other"), ("b7", "b6"), ("hosted", "local"), ("walk2", "walk1")]:
            with self.subTest(field=field):
                changed = first.replace(field, other)
                result = self.receipts("--events", expected, observed.replace(first, changed), 1)
                self.assertEqual(result["missing"], [first.split("\t")])
                self.assertEqual(result["unexpected"], [changed.split("\t")])
        zero = self.receipts("--events", first, first + "\t0", 1)
        self.assertEqual(zero["missing"], [first.split("\t")])
        for bad in ["saved\t2", first + "\t-1", first + "\t1.5", first.replace("b7", "") + "\t1",
                    observed * 2, first + "\t1\tunknown"]:
            with self.subTest(row=bad):
                self.receipts("--events", expected, bad, 2)

    def test_one_arrival_rule_stops_on_a_repeat_even_when_all_ids_match(self):
        key = "web\tsaved\tb8\thosted\twalk5"
        args = ["--events", "--one-arrival", "expected", "received"]
        for count, code in [(1, 0), (0, 1), (2, 1)]:
            with self.subTest(count=count):
                result = self.invoke(INVENTORY, args, {"expected": key, "received": f"{key}\t{count}"}, code)
                self.assertEqual(json.loads(result)["arrivals"], count)
        self.invoke(INVENTORY, args[1:], {"expected": "a", "received": "a"}, 2)

    def test_transport_acknowledgement_is_not_a_handler_result(self):
        key = "ci\trun7.1\thealth"
        delivered = key + "\tdelivered\n"
        handled = key + "\thandled\n"
        result = self.receipts("--alerts", key, delivered, 1)
        self.assertEqual(result["missing"], [key.split("\t")])
        self.assertEqual(result["no_decision"], [key.split("\t")])
        self.assertEqual(result["no_delivery"], [])
        result = self.receipts("--alerts", key, 2 * delivered + handled, 0)
        self.assertEqual(result["deliveries"], 2)
        for receipts in [handled, delivered + 2 * handled, delivered + handled.replace("health", "other"),
                         delivered + handled.replace("run7.1", "run7.2")]:
            with self.subTest(observed=receipts):
                self.receipts("--alerts", key, receipts, 1)
        recovered = self.receipts("--alerts", key, key + "\treconciled", 1)
        self.assertEqual(recovered["reconciled"], [key.split("\t")])
        self.assertEqual(recovered["missing"], [key.split("\t")])
        self.assertEqual(recovered["no_delivery"], [key.split("\t")])
        self.assertEqual(recovered["no_decision"], [])
        extra = self.receipts("--alerts", key, delivered + handled + handled.replace("health", "other"), 1)
        self.assertEqual(extra["unexpected"], [["ci", "run7.1", "other"]])
        self.assertEqual(self.receipts("--alerts", "", "", 1)["expected"], 0)
        self.receipts("--alerts", key, key + "\t202", 2)
        self.receipts("--alerts", key + "\nci\trun7.1\tother", delivered + handled, 2)

    def report(self, outcome="", failures=0):
        counts = f'tests="1" failures="{failures}" errors="0"'
        return (f'<testsuites {counts}><testsuite {counts} skipped="0">'
                f'<testcase classname="note.test.js" name="retry">{outcome}</testcase>'
                '</testsuite></testsuites>')

    def compare(self, broken, fixed, expected):
        output = self.invoke(COMPARE, ["before.xml", "after.xml", "--class-name", "note.test.js",
                                       "--case", "retry", "--message", "expected 1, got 2"],
                             {"before.xml": broken, "after.xml": fixed}, expected)
        if expected:
            self.assertEqual(output, "")

    FAILURE = '<failure type="AssertionError" message="expected 1, got 2"/>'

    def test_only_the_predicted_assertion_counts(self):
        failed = self.report(self.FAILURE, 1)
        passed = self.report()
        self.compare(failed, passed, 0)
        for report in [
            passed, failed.replace("got 2", "got 3"), failed.replace("retry", "other"),
            failed.replace("note.test.js", "unrelated.test.js"),
            failed.replace("AssertionError", "SerializationError"),
            failed.replace('failures="1"', 'failures="0"', 1),
            self.report(self.FAILURE * 2, 1), self.report("<error/>", 1),
        ]:
            with self.subTest(broken=report):
                self.compare(report, passed, 1)

    def test_skipped_extra_and_failed_cases_are_not_clean_passes(self):
        passed = self.report()
        failed = self.report(self.FAILURE, 1)
        for report in [
            failed, self.report("<skipped/>"), self.report("<error/>"),
            passed.replace('skipped="0"', 'skipped="1"'),
            passed.replace('errors="0"', 'errors="1"', 1),
            passed.replace('<testcase ', '<testcase result="skipped" '),
            passed.replace("</testsuite>", "<testcase/></testsuite>"),
            passed.replace('name="retry"', 'name="some other test"'),
        ]:
            with self.subTest(fixed=report):
                self.compare(failed, report, 1)

    def test_missing_and_invalid_inputs_fail_without_a_verdict(self):
        self.assertEqual(self.invoke(INVENTORY, ["no-file", "observed"], {"observed": "a"}, 2), "")
        for report in ["", "<testsuites>", "<!DOCTYPE testcase><testcase/>"]:
            with self.subTest(contents=report):
                self.compare(report, self.report(), 2)


if __name__ == "__main__":
    unittest.main()
