"""Offline selection and failure cases for the public event planner."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skills/main-health"
SCRIPT = SKILL / "scripts/plan.py"


def sample(name):
    return json.loads((SKILL / "assets" / name).read_text())


class HealthPlanTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.profile = sample("profile.json")
        self.events = sample("events.json")

    def invoke(self, profile, events=None, valid=True):
        (self.directory / "profile").write_text(json.dumps(profile))
        args = [sys.executable, str(SCRIPT), "profile"]
        if events is not None:
            (self.directory / "events").write_text(json.dumps(events))
            args.extend(["--events", "events"])
        files = {path: path.read_bytes() for path in self.directory.iterdir()}
        run = subprocess.run(args, cwd=self.directory, capture_output=True, text=True)
        self.assertEqual(files, {path: path.read_bytes() for path in self.directory.iterdir()})
        if valid:
            self.assertEqual(run.returncode, 0, run.stderr)
            return json.loads(run.stdout)
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")
        self.assertNotIn("Traceback", run.stderr)
        self.assertNotIn("sensitive-example", run.stderr)

    def test_demo_routes_once_and_stays_offline(self):
        plan = self.invoke(self.profile, self.events)
        self.assertEqual(plan["mode"], "observe only")
        self.assertEqual(plan["replay"], [
            "workflow-failure", "duplicate", "ignore", "status-failure", "release-check"
        ])
        self.assertEqual(plan["periodicChecks"], {"reconcile": "coordinator", "refresh": "publisher"})

    def test_repository_branch_and_workflow_come_from_the_project(self):
        profile = {"repository": "sample/store", "branch": "release/stable", "workflows": ["build.yaml"]}
        run, _, _, status, release = self.events
        run["body"]["repository"]["full_name"] = profile["repository"]
        run["body"]["workflow_run"].update(
            head_branch="release/stable", path=".github/workflows/build.yaml", conclusion="timed_out"
        )
        plan = self.invoke(profile, [run, status, release])
        self.assertEqual(plan["replay"], ["workflow-failure", "ignore", "ignore"])
        self.assertEqual(list(plan["filters"]), ["workflow-failure"])
        self.assertEqual(plan["periodicChecks"], {"reconcile": "coordinator"})

    def test_only_declared_triggers_reach_each_workflow(self):
        events = []
        for name, trigger, result in [
            ("ci.yml", "push", "failure"),
            ("ci.yml", "schedule", "failure"),
            ("model-check.yml", "push", "failure"),
            ("model-check.yml", "schedule", "timed_out"),
            ("release-merge.yml", "workflow_dispatch", "success"),
            ("release-merge.yml", "schedule", "success"),
        ]:
            delivery = sample("events.json")[0]
            delivery["headers"]["x-github-delivery"] = str(len(events))
            delivery["body"]["workflow_run"].update(
                path=f".github/workflows/{name}", event=trigger, conclusion=result
            )
            events.append(delivery)
        plan = self.invoke(self.profile, events)
        self.assertEqual(plan["replay"], [
            "workflow-failure", "ignore", "ignore", "workflow-failure", "ignore", "release-check",
        ])

    def test_unrelated_or_unfinished_events_do_not_page(self):
        events = []
        for field, value in [
            ("path", ".github/workflows/unrelated.yml"), ("conclusion", "skipped"),
            ("conclusion", "cancelled"), ("event", "pull_request"), ("head_branch", "other"),
        ]:
            delivery = sample("events.json")[0]
            delivery["body"]["workflow_run"][field] = value
            events.append(delivery)
        wrong_repo, pending, _, status, release = self.events
        wrong_repo["body"]["repository"]["full_name"] = "other/booking"
        pending["body"]["action"] = "in_progress"
        status["body"]["context"] = "unrelated"
        release["body"]["workflow_run"]["path"] = ".github/workflows/ci.yml"
        events.extend([wrong_repo, pending, status, release])
        for number, delivery in enumerate(events):
            delivery["headers"]["x-github-delivery"] = str(number)
        self.assertEqual(self.invoke(self.profile, events)["replay"], ["ignore"] * len(events))

    def test_fresh_delivery_rechecks_and_status_requires_branch_membership(self):
        first, next_attempt, _, status, failed_release = self.events
        next_attempt["headers"]["x-github-delivery"] = "next"
        next_attempt["body"]["workflow_run"]["conclusion"] = "startup_failure"
        status["body"]["branches"].insert(0, {"name": "other"})
        other = sample("events.json")[3]
        other["headers"]["x-github-delivery"] = "other"
        other["body"]["branches"] = [{"name": "topic"}]
        failed_release["body"]["workflow_run"]["conclusion"] = "failure"
        replay = self.invoke(self.profile, [first, next_attempt, status, other, failed_release])["replay"]
        self.assertEqual(replay, [
            "workflow-failure", "workflow-failure", "status-failure", "ignore", "workflow-failure"
        ])

    def test_invalid_profiles_cannot_silently_change_scope(self):
        for change in [
            {"repository": "sensitive-example"}, {"branch": ""}, {"progress": "false"},
            {"workflows": []}, {"workflows": ["../outside.yml"]}, {"workflows": ["ci.yml", "ci.yml"]},
            {"workflows": {"release-merge.yml": []}}, {"workflows": {"release-merge.yml": ["pull_request"]}},
            {"workflows": {"release-merge.yml": ["push", "push"]}},
            {"workflows": {"release-merge.yml": ["workflow_dispatch", []]}},
            {"status": None}, {"releaseMerge": "other.yml"}, {"secret": "sensitive-example"},
        ]:
            with self.subTest(field=next(iter(change))):
                self.invoke({**self.profile, **change}, valid=False)

    def test_bad_delivery_fails_before_printing_partial_results(self):
        for invalid in [[], {}, [self.events[0], {}], [None], [{"body": "sensitive-example"}]]:
            self.invoke(self.profile, invalid, valid=False)

    def test_conflicting_trigger_maps_cannot_overwrite_a_workflow(self):
        profile = self.directory / "duplicate"
        profile.write_text('{"repository":"example/book","branch":"main",'
                           '"workflows":{"ci.yml":["push"],"ci.yml":["schedule"]}}')
        run = subprocess.run([sys.executable, str(SCRIPT), str(profile)], capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("duplicate JSON field", run.stderr)
        self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
