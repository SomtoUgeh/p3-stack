#!/usr/bin/env python3
"""Checks on the tracked text of this public repository.

Run with `uv run python tests/test_skill_text.py`.

To also reject private names, list one case-insensitive regular expression per
line in `~/.config/p3-stack/private-names.txt`. That check is skipped when the
file is absent. Failures report only `file:line`, with private text removed.
Line 0 is the path of the file.
"""

from __future__ import annotations

import posixpath
import re
import subprocess
import unittest
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_NAMES = Path.home() / ".config" / "p3-stack" / "private-names.txt"

HOME_PATH = re.compile(r"/(?:home|Users)/[\w.-]+|(?<![a-z0-9_.-])/roo[t]/|[A-Za-z]:[\\/]+(?i:users)[\\/]+\w")
THREAD_ID = re.compile(
    r"(?<![0-9a-f])[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}(?![0-9a-f])"
    r"|launch(?::|%3A)[0-9a-f]{32,}",
    re.IGNORECASE,
)
MARKDOWN_LINK = re.compile(r"(?:\]\(|^ {0,3}\[[^\]]+\]:)\s*<?([^)\s>]+)")
EXTERNAL_OR_PLACEHOLDER = re.compile(r"[a-z][a-z0-9+.-]*:|#|/abs/", re.IGNORECASE)
SUBAGENTS_POINTER = re.compile(
    r"\bsubagents\b[*_`\"')\]]*\s+section\b|\bsection\s+(?:on\s+|named\s+|called\s+)?[*_`\"'(\[]*subagents\b|#subagents\b",
    re.IGNORECASE,
)

SKILL = "skills/p3-mode/SKILL.md"
ORCHESTRATION = "skills/p3-mode/references/orchestration.md"
KEPT_RULES = (
    "Open [`references/orchestration.md`](references/orchestration.md) before you start an agent or a thread, or choose a model.",
    "An orchestrator root launches independent work units (PR or feature owners, releases, cross-machine builds, standalone ops or audits) as standalone top-level threads via `t3_thread_launch`",
    "keeps zero review or ops `delegate_task` sub-agents nested under the root",
    "Inside a self-contained work thread, spawn bounded sub-tasks that belong to that work unit with `delegate_task`.",
    "Never pass `delegatedFrom` on `t3_thread_launch` (reasons in `playbooks/autopilot-full.md`, step 2).",
    "the first line of its brief is `Read <path>/worker.md before anything else.`",
    "You own every delegate's work.",
)

Finding = tuple[str, int]


def tracked_text() -> dict[str, str]:
    names = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.split("\0")
    return {
        name: (ROOT / name).read_text(encoding="utf-8", errors="replace")
        for name in names
        if name and (ROOT / name).is_file()
    }


def private_patterns() -> list[re.Pattern[str]]:
    if not PRIVATE_NAMES.is_file():
        return []
    lines = PRIVATE_NAMES.read_text(encoding="utf-8").splitlines()
    return [re.compile(line.strip(), re.IGNORECASE) for line in lines if line.strip()]


def report(finding: Finding, private: list[re.Pattern[str]]) -> str:
    name, number = finding
    for pattern in (HOME_PATH, THREAD_ID, *private):
        name = pattern.sub("<private>", name)
    return f"{name}:{number}"


def locations(pattern: re.Pattern[str], files: dict[str, str]) -> list[Finding]:
    return [
        (name, number)
        for name, text in files.items()
        for number, line in enumerate([name, *text.splitlines()])
        if pattern.search(line)
    ]


def broken_links(name: str, text: str, tracked: set[str]) -> list[Finding]:
    published = tracked | {str(parent) for path in tracked for parent in PurePosixPath(path).parents}
    folder = posixpath.dirname(name)
    return [
        (name, number)
        for number, line in enumerate(text.splitlines(), 1)
        for target in MARKDOWN_LINK.findall(line)
        if not EXTERNAL_OR_PLACEHOLDER.match(target)
        and posixpath.normpath(posixpath.join(folder, target.split("#")[0])) not in published
    ]


def named_playbooks(skill: str) -> list[tuple[int, str]]:
    section = skill.index("\n## Playbooks\n") + 1
    end = skill.find("\n## ", section)
    body = skill[: end if end != -1 else None].rstrip()
    start = body.rindex("\n\n") + 2
    listed = [
        (start + match.start(), "-".join(match[0].lower().split()))
        for match in re.finditer(r"[^\s,.][^,.]*", body[start:])
    ]
    linked = [(match.start(), match[1]) for match in re.finditer(r"playbooks/([\w-]+)\.md", skill)]
    return [(skill.count("\n", 0, offset) + 1, name) for offset, name in listed + linked]


def missing_rules(skill: str) -> list[str]:
    text = " ".join(skill.split())
    return [rule for rule in KEPT_RULES if rule not in text]


def stale_pointers(name: str, text: str) -> list[Finding]:
    return [(name, text.count("\n", 0, match.start()) + 1) for match in SUBAGENTS_POINTER.finditer(text)]


class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = tracked_text()
        cls.private = private_patterns()

    def assert_none(self, findings: list[Finding]):
        if findings:
            self.fail("\n".join(report(finding, self.private) for finding in findings))

    def test_every_playbook_named_in_the_skill_exists(self):
        named = named_playbooks(self.files[SKILL])
        self.assertTrue(any(name == "session-pickup" for _, name in named), "playbook list not found")
        self.assert_none([
            (SKILL, number)
            for number, name in named
            if f"skills/p3-mode/playbooks/{name}.md" not in self.files
        ])

    def test_relative_links_resolve(self):
        self.assert_none([
            link
            for name, text in self.files.items()
            if name.endswith(".md")
            for link in broken_links(name, text, set(self.files))
        ])

    def test_orchestration_reference_exists(self):
        self.assertIn(ORCHESTRATION, self.files)

    def test_skill_keeps_the_ownership_rules(self):
        self.assertEqual(missing_rules(self.files[SKILL]), [])

    def test_no_pointer_to_the_moved_subagents_text(self):
        self.assert_none([
            pointer
            for name, text in self.files.items()
            if name.startswith("skills/")
            for pointer in stale_pointers(name, text)
        ])

    def test_no_home_paths(self):
        self.assert_none(locations(HOME_PATH, self.files))

    def test_no_full_thread_ids(self):
        self.assert_none(locations(THREAD_ID, self.files))

    def test_no_private_names(self):
        if not self.private:
            self.skipTest("no private-names.txt")
        self.assert_none([hit for pattern in self.private for hit in locations(pattern, self.files)])


class PatternTest(unittest.TestCase):
    def test_home_path_pattern(self):
        for path in ("/home" + "/sam/code", "/Users" + "/sam", "-I/home" + "/sam", "/root" + "/.ssh", "-I/root" + "/sdk", "C:\\users" + "\\sam", "C:/USERS" + "/sam"):
            self.assertRegex(f"see `{path}`", HOME_PATH)
        for text in ("~/.agents/skills", "$HOME/code", "/abs/path.png"):
            self.assertNotRegex(text, HOME_PATH)

    def test_thread_id_pattern(self):
        uuid = "-".join(["0a1b2c3d", "0a1b", "0a1b", "0a1b", "0a1b2c3d4e5f"])
        digest = "0a1b2c3d" * 8
        for thread in (f"mcp:launch:{digest}", f"mcp%3Alaunch%3A{digest}", f"thread:{uuid}", f"handover_{uuid}.md"):
            self.assertRegex(thread, THREAD_ID)
        for text in (f"sha256:{digest}", "mcp:launch:<id>", "025f90e"):
            self.assertNotRegex(text, THREAD_ID)

    def test_report_removes_private_text_from_paths(self):
        name = re.compile(r"orchid\.md$", re.IGNORECASE)
        path = "docs/Orchid.md"
        self.assertEqual(locations(name, {path: "see ORCHID.md"}), [(path, 0), (path, 1)])
        self.assertEqual(report((path, 1), [name]), "docs/<private>:1")
        uuid = "-".join(["0a1b2c3d", "0a1b", "0a1b", "0a1b", "0a1b2c3d4e5f"])
        self.assertEqual(report((f"docs/handover_{uuid}.md", 0), []), "docs/handover_<private>.md:0")

    def test_playbook_names_keep_their_lines_and_path_case(self):
        skill = (
            "see `playbooks/Eval.md`\n\n## Playbooks\n\nintro, text.\n\n"
            "Bug fix, Session\npickup,\nOpening a PR.\n\n## Next\n\nother, words.\n"
        )
        self.assertEqual(
            named_playbooks(skill), [(7, "bug-fix"), (7, "session-pickup"), (9, "opening-a-pr"), (1, "Eval")]
        )

    def test_missing_rule_is_reported(self):
        self.assertEqual(missing_rules("\n".join(KEPT_RULES)), [])
        for rule in KEPT_RULES:
            self.assertEqual(missing_rules(" ".join(kept for kept in KEPT_RULES if kept != rule)), [rule])

    def test_stale_pointer_is_reported(self):
        for pointer in (
            "per the Subagents section",
            "per the **Subagents** section",
            "per the Subagents\nsection",
            "see the section on subagents",
            "[model rules](../SKILL.md#subagents)",
        ):
            self.assertEqual(stale_pointers("a.md", f"text\n{pointer}"), [("a.md", 2)])
        for text in ("## Subagents", "- **Subagents**: default, parallelism", "p3-stack spends extra tokens on subagents"):
            self.assertEqual(stale_pointers("a.md", text), [])

    def test_broken_link_is_reported(self):
        tracked = {"LICENSE", "docs/a.md", "docs/b/c.md"}
        good = "[a](../LICENSE#top) [b](b/) [c](https://example.com) [d](#here)\n[e]: b/c.md"
        self.assertEqual(broken_links("docs/a.md", good, tracked), [])
        for bad in ("[a](missing.md)", "[a]( ./missing.md )", "[a]: missing.md"):
            self.assertEqual(broken_links("docs/a.md", f"text\n{bad}", tracked), [("docs/a.md", 2)])


if __name__ == "__main__":
    unittest.main()
