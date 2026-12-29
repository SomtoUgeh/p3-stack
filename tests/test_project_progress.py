"""Exercise the installed progress skill on local snapshots."""

import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.meters = {}
        self.text = []
        self.html = path.read_text(encoding="utf-8")
        self.feed(self.html)

    def handle_starttag(self, tag, attrs):
        if tag == "progress":
            values = dict(attrs)
            self.meters[values["aria-label"]] = (int(values["value"]), int(values["max"]))

    def handle_data(self, data):
        self.text.append(data.strip())


class ProgressTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        install = tempfile.TemporaryDirectory()
        cls.addClassCleanup(install.cleanup)
        subprocess.run([ROOT / "install.sh", "--project", install.name], check=True, capture_output=True)
        cls.skill = Path(install.name) / ".agents/skills/project-progress"

    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.directory = Path(work.name)
        self.output = self.directory / "page.html"
        self.data = json.loads((self.skill / "assets/example.json").read_text(encoding="utf-8"))

    def render(self, previous=None, rejected=False):
        snapshot = self.directory / "current.json"
        snapshot.write_text(json.dumps(self.data), encoding="utf-8")
        args = [sys.executable, self.skill / "scripts/render.py", snapshot, self.output]
        if previous is not None:
            baseline = self.directory / "previous.json"
            baseline.write_text(json.dumps(previous), encoding="utf-8")
            args += ["--previous", baseline]
        if rejected:
            self.output.write_text("last good page", encoding="utf-8")
        run = subprocess.run(args, cwd=self.directory, capture_output=True, text=True)
        if rejected:
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertEqual(self.output.read_text(encoding="utf-8"), "last good page")
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        return Page(self.output)

    def test_shared_job_counts_once_and_does_not_close_a_promise_or_walk(self):
        page = self.render()
        self.assertEqual(page.meters, {"Promises verified": (1, 3), "Changes accepted": (2, 3)})
        self.assertIn("Needs you", page.text)
        self.assertIn(self.data["walk"]["title"], page.text)
        self.assertIn(self.data["promises"][2]["now"], page.text)
        self.assertIn(self.data["promises"][2]["target"], page.html)

    def test_reopened_promises_show_even_when_the_total_is_unchanged(self):
        previous = deepcopy(self.data)
        first, second, _ = self.data["promises"]
        first.update(state="stale", owner="QA", next="Repeat the restart on the new build.")
        second.update(state="verified", proof="Independent check 5", checked_at="2026-03-19T15:15:00Z")
        page = self.render(previous)
        self.assertEqual(page.meters["Promises verified"], (1, 3))
        self.assertIn("Verified → Recheck due", page.text)
        self.assertIn("Needs you → Verified", page.text)
        self.assertNotIn("Needs you", page.text)

    def test_job_identity_is_visible_even_when_totals_and_titles_stay_the_same(self):
        first, _, third = self.data["jobs"]
        first["id"] = "<storage>"
        before = self.render()
        self.assertIn(f'<storage> · {first["title"]}', before.text)
        self.assertNotIn("<storage>", before.html)
        first["id"], third["id"] = third["id"], first["id"]
        after = self.render()
        self.assertIn(f'J3 · {first["title"]}', after.text)
        self.assertIn(f'<storage> · {third["title"]}', after.text)
        self.assertEqual(before.meters, after.meters)

    def test_empty_work_plan_and_finished_walk_are_independent(self):
        self.data["jobs"] = []
        self.data["walk"].update(state="verified", proof="Walk 32", checked_at="2026-03-19T15:10:00Z")
        page = self.render()
        self.assertIn("No jobs planned", page.text)
        self.assertIn("Checked 19 Mar 2026, 15:10 UTC", page.text)
        self.assertEqual(page.meters, {"Promises verified": (1, 3)})

    def test_only_explicit_completion_counts_and_bad_states_preserve_the_page(self):
        promise = self.data["promises"][2]
        promise["state"] = "blocked"
        self.data["walk"]["state"] = "blocked"
        page = self.render()
        self.assertEqual(page.meters["Promises verified"], (1, 3))
        self.assertEqual(page.text.count("Blocked"), 2)
        for row in (promise, self.data["walk"], self.data["jobs"][1]):
            original = row["state"]
            for state in ("", "pending", "Pending", "unknown", None):
                with self.subTest(row=row["title"], state=state):
                    row["state"] = state
                    self.render(rejected=True)
            row["state"] = original

    def test_unmeasured_target_stays_visible_and_cannot_be_verified(self):
        promise = self.data["promises"][2]
        promise.pop("now")
        promise.pop("measured_at", None)
        page = self.render()
        visible = " ".join(page.text)
        self.assertIn("Not measured", visible)
        self.assertIn(promise["target"], visible)
        self.assertIn(promise["next"], visible)
        promise.update(state="verified", proof="Check 71", checked_at=self.data["as_of"])
        self.render(rejected=True)

    def test_show_reading_time_separately_and_reject_future_or_missing_reading(self):
        promise = self.data["promises"][2]
        self.assertIn("19 Mar 2026, 12:45 UTC", self.render().html)
        promise["measured_at"] = "2026-03-19T15:40:01Z"
        self.render(rejected=True)
        promise["measured_at"] = self.data["as_of"]
        del promise["now"]
        self.render(rejected=True)

    def test_legacy_reading_and_recheck_after_a_new_measurement(self):
        promise = self.data["promises"][2]
        del promise["measured_at"]
        self.assertIn("Date unknown", self.render().html)
        previous = deepcopy(self.data)
        promise["measured_at"] = "2026-03-19T13:00:00Z"
        self.assertIn("Reading changed", self.render(previous).text)
        promise.update(state="verified", proof="Check 71", checked_at="2026-03-19T12:50:00Z")
        self.render(previous, rejected=True)

    def test_only_escaped_display_text_reaches_the_page(self):
        self.data["project"] = "One <note> & two"
        self.data["promises"][0]["proof"] = "private-review-location"
        self.data["jobs"][1]["next"] = "Open <received> to see the note."
        page = self.render()
        self.assertIn(self.data["project"], page.text)
        self.assertIn("Open &lt;received&gt;", page.html)
        self.assertNotIn("<note>", page.html)
        self.assertNotIn("private-review-location", page.html)

    def test_reject_incomplete_or_contradictory_evidence_without_overwriting(self):
        original = deepcopy(self.data)
        cases = [
            ("promises", 0, {"proof": " "}),
            ("promises", 0, {"state": "done"}),
            ("promises", 0, {"checked_at": "2026-03-20T01:00:00Z"}),
            ("promises", 1, {"id": "P1"}),
            ("promises", 1, {"next": ""}),
            ("jobs", 0, {"promises": ["unknown"]}),
            ("jobs", 0, {"promises": ["P1", "P1"]}),
            ("jobs", 0, {"proof": None}),
            ("jobs", 0, {"id": "P1"}),
            ("jobs", 1, {"state": "verified"}),
        ]
        for group, index, change in cases:
            with self.subTest(group=group, change=change):
                self.data = deepcopy(original)
                self.data[group][index].update(change)
                self.render(rejected=True)
        self.data = original
        self.data["walk"]["state"] = "verified"
        self.render(rejected=True)

    def test_reject_partial_refresh_and_stale_verdict(self):
        previous = deepcopy(self.data)
        self.data["jobs"].pop()
        self.render(previous, rejected=True)
        self.data = deepcopy(previous)
        self.data["promises"][0].update(now="One note", target="Two notes")
        self.render(previous, rejected=True)
        for change in ({"project": "Another project"}, {"as_of": "2026-03-19T15:39:00Z"}):
            self.data = {**previous, **change}
            self.render(previous, rejected=True)


if __name__ == "__main__":
    unittest.main()
