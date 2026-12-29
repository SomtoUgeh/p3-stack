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
