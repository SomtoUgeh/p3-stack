#!/usr/bin/env python3
"""Offline unit tests for skills/babysit-pr/scripts/pr-wait.

Loads the script in-process against stub `gh` / `glab` executables and a
temporary state directory, so polling, lock, state, events, and exit codes are
all exercised without network access or real waits.
"""

from __future__ import annotations

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "babysit-pr" / "scripts" / "pr-wait"

STUB = r'''#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path


def main():
    directory = Path(os.environ["STUB_DIR"])
    name = Path(sys.argv[0]).name
    args = sys.argv[1:]
    with open(directory / "calls.jsonl", "a") as handle:
        handle.write(json.dumps({
            "cli": name,
            "argv": args,
            "GITLAB_HOST": os.environ.get("GITLAB_HOST"),
            "GH_HOST": os.environ.get("GH_HOST"),
        }) + "\n")
    rules = json.loads((directory / "rules.json").read_text())
    joined = " ".join(args)
    for index, rule in enumerate(rules):
        if rule.get("cli") and rule["cli"] != name:
            continue
        if not all(part in joined for part in rule.get("match", [])):
            continue
        counter = directory / f"count_{index}"
        seen = int(counter.read_text()) if counter.exists() else 0
        responses = rule.get("responses") or [{}]
        response = responses[min(seen, len(responses) - 1)]
        counter.write_text(str(seen + 1))
        sys.stdout.write(response.get("stdout", ""))
        sys.stderr.write(response.get("stderr", ""))
        sys.exit(response.get("code", 0))
    if name == "glab":
        sys.stderr.write("404 Not Found\n")
    else:
        sys.stderr.write("HTTP 404: Not Found\n")
    sys.exit(1)


main()
'''


def response(stdout: object = None, stderr: str = "", code: int = 0) -> dict:
    return {
        "stdout": "" if stdout is None else (stdout if isinstance(stdout, str) else json.dumps(stdout)),
        "stderr": stderr,
        "code": code,
    }


class PrWaitTest(unittest.TestCase):
    _module_counter = 0

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="pr-wait-test-")
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.stub_dir = self.tmp / "stub"
        self.bin = self.tmp / "bin"
        self.stub_dir.mkdir()
        self.bin.mkdir()
        for name in ("gh", "glab"):
            target = self.bin / name
            target.write_text(STUB)
            target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        patcher = mock.patch.dict(os.environ, {
            "STUB_DIR": str(self.stub_dir),
            "PATH": str(self.bin) + os.pathsep + os.environ["PATH"],
        })
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("GITLAB_HOST", None)
        os.environ.pop("GH_HOST", None)
        self.mod = self.load_script()
        self.mod.STATE_DIR = self.tmp / "state"
        self.mod.STATE_DIR.mkdir(parents=True, exist_ok=True)
        sleep_patch = mock.patch.object(self.mod.time, "sleep", return_value=None)
        sleep_patch.start()
        self.addCleanup(sleep_patch.stop)
        self.set_rules([])

    def load_script(self):
        type(self)._module_counter += 1
        name = f"pr_wait_under_test_{type(self)._module_counter}"
        loader = importlib.machinery.SourceFileLoader(name, str(SCRIPT))
        spec = importlib.util.spec_from_loader(name, loader)
        module = importlib.util.module_from_spec(spec)
        loader.exec_module(module)
        return module

    def set_rules(self, rules: list[dict]) -> None:
        (self.stub_dir / "rules.json").write_text(json.dumps(rules))
        for path in self.stub_dir.glob("count_*"):
            path.unlink()
        calls = self.stub_dir / "calls.jsonl"
        if calls.exists():
            calls.unlink()

    def calls(self) -> list[dict]:
        calls = self.stub_dir / "calls.jsonl"
        if not calls.exists():
            return []
        return [json.loads(line) for line in calls.read_text().splitlines() if line]

    def poll(self, watcher) -> tuple[int | None, str, str]:
        out, err = io.StringIO(), io.StringIO()
        code = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                watcher.poll()
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 1
        return code, out.getvalue(), err.getvalue()

    def poll_until_exit(self, watcher, limit: int = 8) -> tuple[int | None, list[str], list[str]]:
        outputs: list[str] = []
        errors: list[str] = []
        code = None
        for _ in range(limit):
            code, out, err = self.poll(watcher)
            outputs.append(out)
            errors.append(err)
            if code is not None:
                break
            # Mirror Watcher.run(): after a successful poll, flip the baseline and save.
            watcher.baseline = False
            watcher.save()
        return code, outputs, errors

    def expect_exit(self, fn, code: int = 2) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            with self.assertRaises(SystemExit) as caught:
                fn()
        self.assertEqual(caught.exception.code, code, out.getvalue())
        return out.getvalue()

    # --- fixtures -------------------------------------------------------

    def gh_pr(
        self,
        head: str = "a" * 40,
        base: str = "b" * 40,
        state: str = "OPEN",
        merge_state: str = "CLEAN",
        comments: list[dict] | None = None,
        reviews: list[dict] | None = None,
        threads: list[dict] | None = None,
    ) -> dict:
        return {"data": {"viewer": {"login": "me"}, "repository": {"pullRequest": {
            "url": "https://github.com/owner/repo/pull/10",
            "state": state,
            "headRefOid": head,
            "baseRefName": "main",
            "mergeStateStatus": merge_state,
            "author": {"login": "author"},
            "baseRef": {"target": {"oid": base}},
            "comments": {"nodes": comments or []},
            "reviews": {"nodes": reviews or []},
            "reviewThreads": {"nodes": threads or []},
        }}}}

    def github_rules(self, graphql_responses: list[dict], check_responses: list[dict]) -> list[dict]:
        return [
            {"cli": "gh", "match": ["pr view"], "responses": [response({"number": 10})]},
            {"cli": "gh", "match": ["graphql"], "responses": [response(item) for item in graphql_responses]},
            {"cli": "gh", "match": ["pr checks"], "responses": [response([item]) for item in check_responses]},
            {"cli": "gh", "match": ["rules/branches"], "responses": [response(stderr="HTTP 404: Not Found\n", code=1)]},
            {"cli": "gh", "match": ["protection/required_status_checks"], "responses": [response(stderr="HTTP 404: Not Found\n", code=1)]},
            {"cli": "gh", "match": ["repos/owner/repo/compare/"], "responses": [response("0\n")]},
        ]

    def gl_mr(
        self,
        iid: int = 7,
        state: str = "opened",
        sha: str = "c" * 40,
        base: str = "main",
        conflicts: bool = False,
        merge_status: str = "can_be_merged",
        detailed: str = "mergeable",
        pipeline_status: str = "success",
        author: str = "author",
        **overrides,
    ) -> dict:
        mr = {
            "iid": iid,
            "state": state,
            "web_url": f"https://gitlab.example.com/group/sub/repo/-/merge_requests/{iid}",
            "title": "MR title",
            "sha": sha,
            "draft": False,
            "has_conflicts": conflicts,
            "merge_status": merge_status,
            "detailed_merge_status": detailed,
            "target_branch": base,
            "author": {"username": author},
            "head_pipeline": {
                "id": 500,
                "status": pipeline_status,
                "web_url": "https://gitlab.example.com/group/sub/repo/-/pipelines/500",
            },
        }
        mr.update(overrides)
        return mr

    def gitlab_rules(
        self,
        mr_responses: list[dict],
        jobs: list[dict] | None = None,
        discussions: list | list[list] | None = None,
        branch_responses: list[dict] | None = None,
        compare_response: dict | None = None,
        user: str = "me",
    ) -> list[dict]:
        rules: list[dict] = []
        if discussions is not None:
            items = discussions
            if items and isinstance(items[0], list):
                disc_responses = [response(item) for item in items]
            else:
                disc_responses = [response(items)]
            rules.append({"cli": "glab", "match": ["/discussions"], "responses": disc_responses})
        rules.append({"cli": "glab", "match": ["/jobs"], "responses": [response(jobs if jobs is not None else [
            {"name": "unit", "status": "success", "web_url": "https://gitlab.example.com/jobs/1"},
        ])]})
        rules.append({"cli": "glab", "match": ["/changes"], "responses": [response({"changes": [
            {"new_path": "src/a.ts", "old_path": "src/a.ts"},
        ]})]})
        rules.append({"cli": "glab", "match": ["/pipelines"], "responses": [response([])]})
        if branch_responses is None:
            branch_responses = [{"commit": {"id": "b" * 40}}]
        rules.append({"cli": "glab", "match": ["/repository/branches/"],
                      "responses": [response(item) for item in branch_responses]})
        if compare_response is not None:
            rules.append({"cli": "glab", "match": ["repository/compare"], "responses": [response(compare_response)]})
        rules.append({"cli": "glab", "match": ["api user"], "responses": [response({"username": user})]})
        rules.append({"cli": "glab", "match": ["projects/group%2Fsub%2Frepo/merge_requests/7"],
                      "responses": [response(item) for item in mr_responses]})
        return rules

    # --- tests ----------------------------------------------------------

    def test_script_is_executable(self) -> None:
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        self.assertEqual(SCRIPT.read_text().splitlines()[0], "#!/usr/bin/env python3")

    def test_github_green_exits_0_and_persists_state(self) -> None:
        head = "a" * 40
        self.set_rules(self.github_rules(
            [self.gh_pr()],
            [
                {"name": "ci", "bucket": "pending", "link": "https://ci/1", "description": "running"},
                {"name": "ci", "bucket": "pending", "link": "https://ci/1", "description": "running"},
                {"name": "ci", "bucket": "pass", "link": "https://ci/1", "description": "ok"},
                {"name": "ci", "bucket": "pass", "link": "https://ci/1", "description": "ok"},
            ],
        ))
        target = self.mod.parse_target("https://github.com/owner/repo/pull/10", None, "auto", None)
        self.assertEqual(target, ("github", "github.com", "owner/repo", 10))
        watcher = self.mod.Watcher(*target, "green", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 0, errors)
        self.assertEqual(outputs[0], "")
        joined = "".join(outputs)
        self.assertIn(f"#10 green on {head[:7]}: 1 pass", joined)
        self.assertIn("0 unresolved threads", joined)
        self.assertIn("0 commits behind main", joined)
        state_path = self.mod.STATE_DIR / "owner__repo__10.json"
        self.assertTrue(state_path.exists())
        state = json.loads(state_path.read_text())
        self.assertIn(f"checks:{head}", state["reported"])

    def test_github_failed_check_exits_1_after_baseline(self) -> None:
        self.set_rules(self.github_rules(
            [self.gh_pr()],
            [
                {"name": "ci", "bucket": "pending", "link": "https://ci/1", "description": "running"},
                {"name": "ci", "bucket": "fail", "link": "https://ci/1", "description": "boom"},
            ],
        ))
        target = self.mod.parse_target("10", "owner/repo", "github", "github.com")
        watcher = self.mod.Watcher(*target, "green", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 1, errors)
        joined = "".join(outputs)
        self.assertIn("#10 check failed: ci https://ci/1", joined)

    def test_github_any_change_reports_new_comment(self) -> None:
        self.set_rules(self.github_rules(
            [
                self.gh_pr(),
                self.gh_pr(comments=[{
                    "id": "C1", "url": "https://github.com/owner/repo/pull/10#issuecomment-1",
                    "body": "Please rename this", "author": {"login": "reviewer", "__typename": "User"},
                }]),
            ],
            [{"name": "ci", "bucket": "pass", "link": "https://ci/1", "description": "ok"}],
        ))
        target = self.mod.parse_target("10", "owner/repo", "github", "github.com")
        watcher = self.mod.Watcher(*target, "any-change", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 0, errors)
        self.assertIn("#10 comment from reviewer: Please rename this", "".join(outputs))

    def test_gitlab_mr_url_nested_subgroup_and_merged_exit_0(self) -> None:
        head = "c" * 40
        mr_url = "https://gitlab.example.com/group/sub/repo/-/merge_requests/7"
        opened = self.gl_mr(sha=head, state="opened")
        merged = self.gl_mr(sha=head, state="merged")
        self.set_rules(self.gitlab_rules([opened, merged], jobs=[], discussions=[]))
        forge, host, repo, pr = self.mod.parse_target(mr_url, None, "auto", None)
        self.assertEqual((forge, host, repo, pr), ("gitlab", "gitlab.example.com", "group/sub/repo", 7))
        watcher = self.mod.Watcher(forge, host, repo, pr, "ready", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 0, errors)
        self.assertIn(f"#7 merged: {mr_url}", "".join(outputs))
        state_path = self.mod.STATE_DIR / "gitlab__gitlab.example.com__group__sub__repo__7.json"
        self.assertTrue(state_path.exists())
        glab_calls = [call for call in self.calls() if call["cli"] == "glab"]
        self.assertTrue(glab_calls)
        for call in glab_calls:
            self.assertEqual(call["GITLAB_HOST"], "gitlab.example.com")
        endpoints = [" ".join(call["argv"]) for call in glab_calls]
        self.assertTrue(any("projects/group%2Fsub%2Frepo/merge_requests/7" in endpoint for endpoint in endpoints))
        self.assertTrue(any("projects/group%2Fsub%2Frepo/merge_requests/7/discussions" in endpoint for endpoint in endpoints))

    def test_gitlab_ready_blocked_by_unresolved_threads_exit_1(self) -> None:
        head = "c" * 40
        mr = self.gl_mr(sha=head)
        jobs = [
            {"name": "unit", "status": "success", "web_url": "https://gitlab.example.com/jobs/1"},
            {"name": "greptile", "status": "success", "web_url": "https://gitlab.example.com/jobs/2"},
        ]
        discussions = [{"notes": [{
            "id": 11, "type": "DiffNote", "system": False, "body": "Fix this branch",
            "author": {"username": "reviewer"}, "resolvable": True, "resolved": False,
            "position": {"new_path": "src/a.ts", "new_line": 4},
        }]}]
        self.set_rules(self.gitlab_rules(
            [mr, mr, mr], jobs=jobs, discussions=discussions,
            compare_response={"commits": []},
        ))
        target = self.mod.parse_target("7", "group/sub/repo", "gitlab", "gitlab.example.com")
        watcher = self.mod.Watcher(*target, "ready", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 1, errors)
        joined = "".join(outputs)
        self.assertIn("blocked by 1 unresolved threads", joined)
        self.assertIn("https://gitlab.example.com/group/sub/repo/-/merge_requests/7#note_11", joined)

    def test_gitlab_ready_behind_exits_1(self) -> None:
        head = "c" * 40
        mr = self.gl_mr(sha=head, detailed="need_rebase")
        jobs = [
            {"name": "unit", "status": "success", "web_url": "https://gitlab.example.com/jobs/1"},
            {"name": "greptile", "status": "success", "web_url": "https://gitlab.example.com/jobs/2"},
        ]
        self.set_rules(self.gitlab_rules(
            [mr, mr, mr], jobs=jobs, discussions=[], compare_response={"commits": [{"id": "x"}]},
        ))
        target = self.mod.parse_target("7", "group/sub/repo", "gitlab", "gitlab.example.com")
        watcher = self.mod.Watcher(*target, "ready", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 1, errors)
        self.assertIn("merge state is BEHIND: update the branch from main before merging", "".join(outputs))

    def test_gitlab_dirty_conflict_exits_1(self) -> None:
        mr = self.gl_mr(conflicts=True, detailed="conflict")
        self.set_rules(self.gitlab_rules([mr, mr], jobs=[], discussions=[]))
        target = self.mod.parse_target("7", "group/sub/repo", "gitlab", "gitlab.example.com")
        watcher = self.mod.Watcher(*target, "ready", 5)
        code, outputs, errors = self.poll_until_exit(watcher, limit=1)
        self.assertEqual(code, 1, errors)
        self.assertIn("merge state is DIRTY: the branch conflicts with main, rebase it", "".join(outputs))

    def test_gitlab_any_change_new_comment(self) -> None:
        mr = self.gl_mr()
        notes = [{"notes": [{
            "id": 42, "system": False, "body": "Looks good now",
            "author": {"username": "reviewer"},
        }]}]
        self.set_rules(self.gitlab_rules(
            [mr, mr, mr], jobs=[], discussions=[[], notes],
        ))
        target = self.mod.parse_target("7", "group/sub/repo", "gitlab", "gitlab.example.com")
        watcher = self.mod.Watcher(*target, "any-change", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 0, errors)
        self.assertIn(
            "#7 comment from reviewer: Looks good now https://gitlab.example.com/group/sub/repo/-/merge_requests/7#note_42",
            "".join(outputs),
        )

    def test_gitlab_base_moved_overlap_event(self) -> None:
        head = "c" * 40
        old_base = "1" * 40
        new_base = "2" * 40
        mr = self.gl_mr(sha=head)
        self.set_rules(self.gitlab_rules(
            [mr, mr, mr, mr],
            jobs=[],
            discussions=[],
            branch_responses=[
                {"commit": {"id": old_base}},
                {"commit": {"id": old_base}},
                {"commit": {"id": new_base}},
            ],
            compare_response={"diffs": [
                {"new_path": "src/a.ts", "old_path": "src/a.ts"},
                {"new_path": "src/b.ts", "old_path": "src/b.ts"},
            ], "commits": []},
        ))
        target = self.mod.parse_target("7", "group/sub/repo", "gitlab", "gitlab.example.com")
        watcher = self.mod.Watcher(*target, "any-change", 5)
        code, outputs, errors = self.poll_until_exit(watcher)
        self.assertEqual(code, 0, errors)
        joined = "".join(outputs)
        self.assertIn("main moved to 2222222 and touches files in this PR: src/a.ts", joined)
        self.assertNotIn("src/b.ts", joined)

    def test_lock_rejects_second_watcher(self) -> None:
        self.mod.STATE_DIR.mkdir(parents=True, exist_ok=True)
        key = self.mod.state_key("gitlab", "gitlab.example.com", "group/sub/repo", 7)
        handle = self.mod.lock(key, "group/sub/repo!7")
        self.addCleanup(handle.close)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            with self.assertRaises(SystemExit) as caught:
                self.mod.lock(key, "group/sub/repo!7")
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("already watches group/sub/repo!7", out.getvalue())
        self.assertTrue((self.mod.STATE_DIR / f"{key}.lock").exists())

    def test_bad_inputs_exit_2(self) -> None:
        parse = self.mod.parse_target
        self.assertIn("missing PR or MR number", self.expect_exit(lambda: parse(None, None, "auto", None)))
        self.assertIn("is not a PR/MR number or URL", self.expect_exit(lambda: parse("nope", None, "auto", None)))
        self.assertIn("is not a valid PR/MR number", self.expect_exit(lambda: parse("#0", None, "auto", None)))
        self.assertIn(
            "is not owner/name",
            self.expect_exit(lambda: parse("1", "group/sub/repo", "github", "github.com")),
        )
        self.assertIn(
            "is not a GitLab project path",
            self.expect_exit(lambda: parse("1", "single", "gitlab", "gitlab.example.com")),
        )
        self.set_rules([
            {"cli": "gh", "match": ["pr view"], "responses": [response(stderr="HTTP 404: Not Found\n", code=1)]},
        ])
        self.assertIn(
            "cannot read owner/repo#99",
            self.expect_exit(lambda: parse("99", "owner/repo", "github", "github.com")),
        )

    def test_run_retries_transient_then_reports_unreachable(self) -> None:
        head = "a" * 40
        rules = self.github_rules([self.gh_pr(head=head)], [{"name": "ci", "bucket": "pass", "link": "https://ci/1", "description": "ok"}])
        # Make every poll transiently fail after validation.
        rules = [rule for rule in rules if "pr view" in rule["match"]] + [
            {"cli": "gh", "match": ["graphql"], "responses": [response(stderr="HTTP 503 Service Unavailable\n", code=1)]},
        ]
        self.set_rules(rules)
        target = self.mod.parse_target("10", "owner/repo", "github", "github.com")
        watcher = self.mod.Watcher(*target, "green", 5)
        out, err = io.StringIO(), io.StringIO()
        code = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                watcher.run()
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 1
        self.assertEqual(code, 1)
        self.assertIn("pr-wait stopped: forge unreachable", out.getvalue())


if __name__ == "__main__":
    unittest.main()
