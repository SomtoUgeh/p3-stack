#!/usr/bin/env python3
"""Checks on the tracked text of this public repository.

Run with `uv run python tests/test_skill_text.py`.

To also reject private names, list one case-insensitive regular expression per
line in `~/.config/p3-stack/private-names.txt`. That check is skipped when the
file is absent. Failures report only `file:line`, with private names removed.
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


def redact(finding: str, private: list[re.Pattern[str]]) -> str:
    for pattern in private:
        finding = pattern.sub("<private>", finding)
    return finding


def locations(pattern: re.Pattern[str], files: dict[str, str]) -> list[str]:
    return [
        f"{name}:{number}"
        for name, text in files.items()
        for number, line in enumerate([name, *text.splitlines()])
        if pattern.search(line)
    ]


def broken_links(name: str, text: str, tracked: set[str]) -> list[str]:
    published = tracked | {str(parent) for path in tracked for parent in PurePosixPath(path).parents}
    folder = posixpath.dirname(name)
    return [
        f"{name}:{number}"
        for number, line in enumerate(text.splitlines(), 1)
        for target in MARKDOWN_LINK.findall(line)
        if not EXTERNAL_OR_PLACEHOLDER.match(target)
        and posixpath.normpath(posixpath.join(folder, target.split("#")[0])) not in published
    ]


def named_playbooks(skill: str) -> list[tuple[int, str]]:
    lines = skill.rstrip().splitlines()
    titles = lines[-1].rstrip(".").split(",")
    listed = [(len(lines), title.strip().lower().replace(" ", "-")) for title in titles]
    linked = [
        (number, name)
        for number, line in enumerate(lines, 1)
        for name in re.findall(r"playbooks/([\w-]+)\.md", line)
    ]
    return listed + linked


class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = tracked_text()
        cls.private = private_patterns()

    def assert_none(self, findings: list[str]):
        if findings:
            self.fail("\n".join(redact(finding, self.private) for finding in findings))

    def test_every_playbook_named_in_the_skill_exists(self):
        skill = "skills/p3-mode/SKILL.md"
        named = named_playbooks(self.files[skill])
        self.assertTrue(any(name == "session-pickup" for _, name in named), "playbook list not found")
        self.assert_none([
            f"{skill}:{number}"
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

    def test_private_names_are_found_in_paths_and_redacted(self):
        name = re.compile("orchid", re.IGNORECASE)
        hits = locations(name, {"docs/Orchid.md": "about ORCHID"})
        self.assertEqual([redact(hit, [name]) for hit in hits], ["docs/<private>.md:0", "docs/<private>.md:1"])

    def test_broken_link_is_reported(self):
        tracked = {"LICENSE", "docs/a.md", "docs/b/c.md"}
        good = "[a](../LICENSE#top) [b](b/) [c](https://example.com) [d](#here)\n[e]: b/c.md"
        self.assertEqual(broken_links("docs/a.md", good, tracked), [])
        for bad in ("[a](missing.md)", "[a]( ./missing.md )", "[a]: missing.md"):
            self.assertEqual(broken_links("docs/a.md", f"text\n{bad}", tracked), ["docs/a.md:2"])


if __name__ == "__main__":
    unittest.main()
