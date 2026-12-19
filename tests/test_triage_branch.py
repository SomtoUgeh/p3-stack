#!/usr/bin/env python3
"""Offline unit tests for skills/catch-up/scripts/triage-branch.

Uses real temporary git repos and stub `gh` / `glab` executables on PATH.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "catch-up" / "scripts" / "triage-branch"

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


def run_git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    )
    return proc.stdout.strip()


def rev(repo: Path, ref: str) -> str:
    return run_git(repo, "rev-parse", ref)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def append(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(text)


class TriageBranchTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="triage-branch-test-")
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.stub_dir = self.tmp / "stub"
        self.stub_bin = self.tmp / "bin"
        self.stub_bin.mkdir()
        self.stub_dir.mkdir()
        for name in ("gh", "glab"):
            target = self.stub_bin / name
            target.write_text(STUB)
            target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        self.counter = 0
        self.set_rules([])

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

    def env(self, extra: dict[str, str] | None = None, path: str | None = None) -> dict[str, str]:
        env = os.environ.copy()
        env.pop("GITLAB_HOST", None)
        env.pop("GH_HOST", None)
        env["STUB_DIR"] = str(self.stub_dir)
        env["PATH"] = path or (str(self.stub_bin) + os.pathsep + os.environ["PATH"])
        if extra:
            env.update(extra)
        return env

    def run_triage(
        self,
        repo: Path,
        args: list[str] | None = None,
        extra_env: dict[str, str] | None = None,
        path: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--repo-dir", str(repo), *(args or [])],
            capture_output=True,
            text=True,
            env=self.env(extra_env, path),
        )

    def report(self, repo: Path, args: list[str] | None = None, extra_env: dict[str, str] | None = None) -> dict:
        proc = self.run_triage(repo, args, extra_env)
        if proc.returncode != 0:
            self.fail(f"triage-branch failed ({proc.returncode}): {proc.stderr}\n{proc.stdout}")
        return json.loads(proc.stdout)

    def make_repo(self, remote_url: str, advance_main: bool = True, branch_dirties: bool = True) -> tuple[Path, dict]:
        self.counter += 1
        repo = self.tmp / f"repo-{self.counter}"
        repo.mkdir()
        run_git(repo, "init", "-q")
        run_git(repo, "symbolic-ref", "HEAD", "refs/heads/main")
        run_git(repo, "config", "user.email", "t@t")
        run_git(repo, "config", "user.name", "t")
        run_git(repo, "config", "commit.gpgsign", "false")
        write(repo / "src/shared.ts", "base\n")
        write(repo / "src/deleted.ts", "old\n")
        write(repo / "src/other.ts", "other\n")
        write(
            repo / "verify/app.covered.txt",
            "# Sync commit: `abc`\n" + "0" * 40 + "  src/shared.ts\n",
        )
        run_git(repo, "add", "-A")
        run_git(repo, "commit", "-q", "-m", "base")
        base_sha = rev(repo, "HEAD")
        run_git(repo, "checkout", "-q", "-b", "feat/work")
        if branch_dirties:
            append(repo / "src/shared.ts", "branch\n")
            append(repo / "src/deleted.ts", "branch edit\n")
            write(repo / "migrations/0001_init.sql", "create table t;\n")
            write(repo / "src/new.ts", "new\n")
        else:
            write(repo / "src/clean.ts", "clean\n")
        run_git(repo, "add", "-A")
        run_git(repo, "commit", "-q", "-m", "work")
        branch_head = rev(repo, "HEAD")
        if advance_main:
            run_git(repo, "checkout", "-q", "main")
            append(repo / "src/shared.ts", "main\n")
            (repo / "src/deleted.ts").unlink()
            write(repo / "src/base-only.ts", "base only\n")
            run_git(repo, "add", "-A")
            run_git(repo, "commit", "-q", "-m", "main moves")
            main_sha = rev(repo, "HEAD")
            run_git(repo, "checkout", "-q", "feat/work")
        else:
            main_sha = base_sha
        run_git(repo, "remote", "add", "origin", remote_url)
        run_git(repo, "update-ref", "refs/remotes/origin/main", main_sha)
        run_git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        return repo, {"branch_head": branch_head, "main_sha": main_sha, "base_sha": base_sha}

    def mark_pushed(self, repo: Path, branch: str = "feat/work") -> None:
        head = rev(repo, "HEAD")
        run_git(repo, "update-ref", f"refs/remotes/origin/{branch}", head)
        run_git(repo, "branch", f"--set-upstream-to=origin/{branch}", branch)

    # ------------------------------------------------------------------

    def test_script_is_executable(self) -> None:
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        self.assertEqual(SCRIPT.read_text().splitlines()[0], "#!/usr/bin/env python3")

    def test_gitlab_nested_subgroup_merged_mr_report(self) -> None:
        repo, shas = self.make_repo("git@gitlab.example.com:group/sub/project.git")
        self.mark_pushed(repo)
        head = shas["branch_head"]
        mr_url = "https://gitlab.example.com/group/sub/project/-/merge_requests/12"
        mr = {
            "iid": 12,
            "state": "merged",
            "web_url": mr_url,
            "title": "Work",
            "sha": head,
            "draft": False,
            "has_conflicts": False,
            "merge_status": "can_be_merged",
            "detailed_merge_status": "mergeable",
            "target_branch": "main",
            "author": {"username": "alice"},
            "head_pipeline": {
                "id": 500,
                "status": "success",
                "web_url": "https://gitlab.example.com/group/sub/project/-/pipelines/500",
            },
        }
        discussions = [
            {
                "notes": [{
                    "id": 1, "type": "DiffNote", "system": False, "body": "resolved note",
                    "author": {"username": "bob"}, "resolvable": True, "resolved": True,
                    "position": {"new_path": "src/shared.ts", "new_line": 2},
                }]
            },
            {
                "notes": [{
                    "id": 2, "type": "DiffNote", "system": False, "body": "please fix",
                    "author": {"username": "carol"}, "resolvable": True, "resolved": False,
                    "position": {"new_path": "src/shared.ts", "new_line": 3},
                }]
            },
            {
                "notes": [{"id": 3, "system": True, "body": "added 1 commit", "author": {"username": "alice"}}]
            },
        ]
        jobs = [
            {"name": "test", "status": "success", "web_url": "https://gitlab.example.com/jobs/1"},
            {"name": "lint", "status": "failed", "web_url": "https://gitlab.example.com/jobs/2"},
        ]
        self.set_rules([
            {"match": ["/discussions"], "responses": [{"stdout": json.dumps(discussions)}]},
            {"match": ["/jobs"], "responses": [{"stdout": json.dumps(jobs)}]},
            {"match": ["/repository/branches/"], "responses": [{"stdout": json.dumps({"commit": {"id": shas["main_sha"]}})}]},
            {"match": ["projects/group%2Fsub%2Fproject/merge_requests?state=all"],
             "responses": [{"stdout": json.dumps([mr])}]},
            {"match": ["projects/group%2Fsub%2Fproject/merge_requests/12"],
             "responses": [{"stdout": json.dumps(mr)}]},
            {"match": ["api user"], "responses": [{"stdout": json.dumps({"username": "me"})}]},
        ])
        report = self.report(repo, extra_env={"GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["forge"], "gitlab")
        self.assertEqual(report["host"], "gitlab.example.com")
        self.assertEqual(report["repo"], "group/sub/project")
        self.assertEqual(report["branch"], "feat/work")
        self.assertEqual(report["base_ref"], "origin/main")
        self.assertEqual(report["head_sha"], head)
        self.assertEqual(report["commits_ahead"], 1)
        self.assertEqual(report["commits_behind"], 1)
        self.assertEqual(report["dirty_tracked"], 0)
        self.assertEqual(report["dirty_untracked"], 0)
        self.assertEqual(report["unpushed_commits"], 0)
        self.assertEqual(Path(report["worktree_path"]), repo.resolve())
        self.assertEqual(report["review_lookup"], "ok")
        review = report["review_request"]
        self.assertEqual(review["number"], 12)
        self.assertEqual(review["iid"], 12)
        self.assertEqual(review["url"], mr_url)
        self.assertEqual(review["state"], "merged")
        self.assertFalse(review["draft"])
        self.assertFalse(review["conflicts"])
        self.assertEqual(review["merge_status"], "mergeable")
        self.assertEqual(review["head_sha"], head)
        self.assertEqual(review["checks"]["state"], "failing")
        self.assertEqual(review["checks"]["failing"], 1)
        self.assertEqual(review["checks"]["failed"], ["lint"])
        self.assertEqual(review["checks"]["pipeline_status"], "success")
        self.assertEqual(review["unresolved_threads"], 1)
        self.assertEqual(report["overlap_files"], ["src/deleted.ts", "src/shared.ts"])
        self.assertEqual(report["touched_migrations"], ["migrations/0001_init.sql"])
        self.assertEqual(report["touched_covered_txt"], ["verify/app.covered.txt"])
        self.assertEqual(report["suggested_disposition"], "DROP_MERGED")
        self.assertIsInstance(report["open_processes"], list)
        self.assertTrue(any(w["path"] == str(repo.resolve()) for w in report["worktrees"]))
        glab_calls = [c for c in self.calls() if c["cli"] == "glab"]
        self.assertTrue(glab_calls)
        for call in glab_calls:
            self.assertEqual(call["GITLAB_HOST"], "gitlab.example.com")
        self.assertTrue(any("projects/group%2Fsub%2Fproject/merge_requests?state=all" in " ".join(c["argv"]) for c in glab_calls))

    def test_github_clean_continue_and_text_output(self) -> None:
        repo, shas = self.make_repo("https://github.com/owner/repo.git", advance_main=False, branch_dirties=False)
        self.mark_pushed(repo)
        head = shas["branch_head"]
        pr = {
            "number": 5,
            "url": "https://github.com/owner/repo/pull/5",
            "state": "OPEN",
            "isDraft": False,
            "mergeable": "MERGEABLE",
            "mergeStateStatus": "CLEAN",
            "headRefOid": head,
            "title": "Clean work",
            "statusCheckRollup": [{
                "__typename": "CheckRun", "name": "ci", "status": "COMPLETED",
                "conclusion": "SUCCESS", "detailsUrl": "https://github.com/owner/repo/runs/1",
            }],
        }
        threads = {"data": {"repository": {"pullRequest": {"reviewThreads": {
            "nodes": [{"isResolved": True}, {"isResolved": False}],
            "pageInfo": {"hasNextPage": False},
        }}}}}
        self.set_rules([
            {"match": ["pr list"], "responses": [{"stdout": json.dumps([pr])}]},
            {"match": ["graphql"], "responses": [{"stdout": json.dumps(threads)}]},
        ])
        report = self.report(repo, ["--base", "origin/main"])
        self.assertEqual(report["forge"], "github")
        self.assertEqual(report["host"], "github.com")
        self.assertEqual(report["repo"], "owner/repo")
        self.assertEqual(report["commits_ahead"], 1)
        self.assertEqual(report["commits_behind"], 0)
        self.assertEqual(report["unpushed_commits"], 0)
        self.assertEqual(report["dirty_tracked"], 0)
        self.assertEqual(report["dirty_untracked"], 0)
        self.assertEqual(report["overlap_files"], [])
        self.assertEqual(report["touched_migrations"], [])
        self.assertEqual(report["touched_covered_txt"], [])
        self.assertEqual(report["review_lookup"], "ok")
        review = report["review_request"]
        self.assertEqual(review["number"], 5)
        self.assertEqual(review["url"], "https://github.com/owner/repo/pull/5")
        self.assertEqual(review["state"], "open")
        self.assertFalse(review["draft"])
        self.assertFalse(review["conflicts"])
        self.assertEqual(review["merge_status"], "CLEAN")
        self.assertEqual(review["head_sha"], head)
        self.assertEqual(review["checks"]["state"], "passing")
        self.assertEqual(review["checks"]["total"], 1)
        self.assertEqual(review["checks"]["failed"], [])
        self.assertEqual(review["unresolved_threads"], 1)
        self.assertEqual(report["suggested_disposition"], "CLEAN_CONTINUE")
        text = self.run_triage(repo, ["--base", "origin/main", "--text"])
        self.assertEqual(text.returncode, 0, text.stderr)
        self.assertIn("forge: github", text.stdout)
        self.assertIn("review_request: 5 open", text.stdout)
        self.assertIn("suggested_disposition: CLEAN_CONTINUE", text.stdout)

    def test_conceptual_drift_modernize_and_dirty(self) -> None:
        repo, shas = self.make_repo("git@gitlab.example.com:group/sub/repo.git")
        self.mark_pushed(repo)
        self.set_rules([
            {"match": ["merge_requests?state=all"], "responses": [{"stdout": "[]"}]},
            {"match": ["repository/commits/"], "responses": [{"stdout": "[]"}]},
        ])
        report = self.report(repo, extra_env={"GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["forge"], "gitlab")
        self.assertEqual(report["repo"], "group/sub/repo")
        self.assertEqual(report["review_lookup"], "no_review_request")
        self.assertIsNone(report["review_request"])
        self.assertEqual(report["overlap_files"], ["src/deleted.ts", "src/shared.ts"])
        self.assertEqual(report["suggested_disposition"], "CONCEPTUAL_DRIFT")

        # DIRTY_OR_UNPUSHED takes precedence over drift once local work exists.
        append(repo / "src/shared.ts", "dirty\n")
        write(repo / "notes.tmp", "untracked\n")
        report = self.report(repo, extra_env={"GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["dirty_tracked"], 1)
        self.assertEqual(report["dirty_untracked"], 1)
        self.assertEqual(report["suggested_disposition"], "DIRTY_OR_UNPUSHED")

        # A clean branch with no upstream and a remote loses its unpushed count flag.
        clean_repo, shas = self.make_repo("git@gitlab.example.com:group/sub/repo.git", advance_main=False, branch_dirties=False)
        report = self.report(clean_repo, extra_env={"GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["unpushed_commits"], 1)
        self.assertEqual(report["dirty_tracked"], 0)
        self.assertEqual(report["suggested_disposition"], "DIRTY_OR_UNPUSHED")

    def test_modernize_when_behind_without_overlap(self) -> None:
        repo, shas = self.make_repo("git@gitlab.example.com:group/sub/repo.git", advance_main=False, branch_dirties=False)
        run_git(repo, "checkout", "-q", "main")
        write(repo / "src/main-only.ts", "main\n")
        run_git(repo, "add", "-A")
        run_git(repo, "commit", "-q", "-m", "main only")
        main_sha = rev(repo, "HEAD")
        run_git(repo, "checkout", "-q", "feat/work")
        run_git(repo, "update-ref", "refs/remotes/origin/main", main_sha)
        self.mark_pushed(repo)
        self.set_rules([
            {"match": ["merge_requests?state=all"], "responses": [{"stdout": "[]"}]},
            {"match": ["repository/commits/"], "responses": [{"stdout": "[]"}]},
        ])
        report = self.report(repo, extra_env={"GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["commits_behind"], 1)
        self.assertEqual(report["overlap_files"], [])
        self.assertEqual(report["suggested_disposition"], "MODERNIZE")

    def test_drop_closed_from_github(self) -> None:
        repo, shas = self.make_repo("git@github.com:owner/repo.git", advance_main=False, branch_dirties=False)
        self.mark_pushed(repo)
        closed = {
            "number": 9,
            "url": "https://github.com/owner/repo/pull/9",
            "state": "CLOSED",
            "isDraft": False,
            "mergeable": "UNKNOWN",
            "mergeStateStatus": "UNKNOWN",
            "headRefOid": shas["branch_head"],
            "title": "Old",
            "statusCheckRollup": [],
        }
        threads = {"data": {"repository": {"pullRequest": {"reviewThreads": {
            "nodes": [], "pageInfo": {"hasNextPage": False},
        }}}}}
        self.set_rules([
            {"match": ["pr list"], "responses": [{"stdout": json.dumps([closed])}]},
            {"match": ["graphql"], "responses": [{"stdout": json.dumps(threads)}]},
        ])
        report = self.report(repo, ["--base", "origin/main"])
        self.assertEqual(report["review_request"]["state"], "closed")
        self.assertEqual(report["suggested_disposition"], "DROP_CLOSED")

    def test_cli_missing_and_auth_unavailable(self) -> None:
        repo, shas = self.make_repo("git@github.com:owner/repo.git", advance_main=False, branch_dirties=False)
        self.mark_pushed(repo)
        minimal = self.tmp / "minimal-bin"
        minimal.mkdir()
        git_bin = shutil.which("git")
        self.assertIsNotNone(git_bin)
        (minimal / "git").symlink_to(git_bin)
        report = self.report(repo, [], extra_env={"PATH": str(minimal)})
        self.assertEqual(report["review_lookup"], "cli_missing")
        self.assertIsNone(report["review_request"])

        self.set_rules([
            {"match": ["pr list"], "responses": [
                {"code": 1, "stderr": "To get started with GitHub CLI, please run: gh auth login\n"}
            ]},
        ])
        report = self.report(repo)
        self.assertEqual(report["review_lookup"], "auth_unavailable")
        self.assertIsNone(report["review_request"])

        gl_repo, _ = self.make_repo("git@gitlab.example.com:group/sub/repo.git", advance_main=False, branch_dirties=False)
        self.mark_pushed(gl_repo)
        self.set_rules([
            {"match": ["merge_requests?state=all"], "responses": [
                {"code": 1, "stderr": "401 Unauthorized: token expired\n"}
            ]},
        ])
        report = self.report(gl_repo, extra_env={"GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["review_lookup"], "auth_unavailable")
        self.assertIsNone(report["review_request"])

    def test_remote_url_variants_and_self_hosted_gitlab(self) -> None:
        repo, _ = self.make_repo("ssh://git@gitlab.example.com:2222/group/sub/repo.git", advance_main=False, branch_dirties=False)
        self.mark_pushed(repo)
        minimal = self.tmp / "minimal-bin2"
        minimal.mkdir()
        (minimal / "git").symlink_to(shutil.which("git"))
        report = self.report(repo, extra_env={"PATH": str(minimal), "GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["forge"], "gitlab")
        self.assertEqual(report["host"], "gitlab.example.com:2222")
        self.assertEqual(report["repo"], "group/sub/repo")
        self.assertEqual(report["review_lookup"], "cli_missing")

        repo2, _ = self.make_repo("https://oauth2:secret@gitlab.example.com/team/sub/deep/repo", advance_main=False, branch_dirties=False)
        self.mark_pushed(repo2)
        report = self.report(repo2, extra_env={"PATH": str(minimal), "GITLAB_HOST": "gitlab.example.com"})
        self.assertEqual(report["forge"], "gitlab")
        self.assertEqual(report["host"], "gitlab.example.com")
        self.assertEqual(report["repo"], "team/sub/deep/repo")

    def test_fetch_flag_and_bad_repo_dir(self) -> None:
        repo = self.tmp / "local-repo"
        repo.mkdir()
        run_git(repo, "init", "-q")
        run_git(repo, "symbolic-ref", "HEAD", "refs/heads/main")
        run_git(repo, "config", "user.email", "t@t")
        run_git(repo, "config", "user.name", "t")
        run_git(repo, "config", "commit.gpgsign", "false")
        write(repo / "a.txt", "a\n")
        run_git(repo, "add", "-A")
        run_git(repo, "commit", "-q", "-m", "a")
        bare = self.tmp / "bare.git"
        run_git(self.tmp, "init", "-q", "--bare", str(bare))
        run_git(repo, "remote", "add", "origin", str(bare))
        run_git(repo, "push", "-q", "origin", "main")
        proc = self.run_triage(repo, ["--fetch", "--base", "main"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["head_sha"], rev(repo, "HEAD"))
        self.assertEqual(report["base_ref"], "main")
        self.assertEqual(report["review_lookup"], "no_remote")

        not_git = self.tmp / "not-git"
        not_git.mkdir()
        bad = self.run_triage(not_git)
        self.assertEqual(bad.returncode, 2)
        self.assertIn("not inside a git worktree", bad.stderr)


if __name__ == "__main__":
    unittest.main()
