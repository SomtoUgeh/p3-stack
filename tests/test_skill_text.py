#!/usr/bin/env python3
"""Checks on the tracked text of this public repository.

Run with `uv run python tests/test_skill_text.py`.

To also reject private names, list one case-insensitive regular expression per
line in `~/.config/p3-stack/private-names.txt`. That check is skipped when the
file is absent. Text and link failures report only the file and line.
"""

from __future__ import annotations

import posixpath
import re
import subprocess
import unittest
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_NAMES = Path.home() / ".config" / "p3-stack" / "private-names.txt"

HOME_PATH = re.compile(r"/(?:home|Users)/[\w.-]+|(?<![\w.-])/roo[t]/|[A-Za-z]:\\+[Uu]sers\\+\w")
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


def locations(pattern: re.Pattern[str], files: dict[str, str]) -> list[str]:
    return [
        f"{name}:{number}"
        for name, text in files.items()
        for number, line in enumerate(text.splitlines(), 1)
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


def named_playbooks(skill: str) -> set[str]:
    titles = skill.split("\n## Playbooks\n")[1].strip().split("\n\n")[-1]
    listed = {title.strip().lower().replace(" ", "-") for title in titles.rstrip(".").split(",")}
    return listed | set(re.findall(r"playbooks/([\w-]+)\.md", skill))


class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = tracked_text()

    def test_every_playbook_named_in_the_skill_exists(self):
        names = named_playbooks(self.files["skills/p3-mode/SKILL.md"])
        self.assertIn("session-pickup", names)
        missing = [n for n in sorted(names) if f"skills/p3-mode/playbooks/{n}.md" not in self.files]
        self.assertEqual(missing, [])

    def test_relative_links_resolve(self):
        broken = [
            link
            for name, text in self.files.items()
            if name.endswith(".md")
            for link in broken_links(name, text, set(self.files))
        ]
        self.assertEqual(broken, [])

    def test_no_home_paths(self):
        self.assertEqual(locations(HOME_PATH, self.files), [])

    def test_no_full_thread_ids(self):
        self.assertEqual(locations(THREAD_ID, self.files), [])

    def test_no_private_names(self):
        if not PRIVATE_NAMES.is_file():
            self.skipTest("no private-names.txt")
        lines = PRIVATE_NAMES.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, 1):
            if line.strip():
                with self.subTest(pattern_line=number):
                    pattern = re.compile(line.strip(), re.IGNORECASE)
                    self.assertEqual(locations(pattern, self.files), [])


class PatternTest(unittest.TestCase):
    def test_home_path_pattern(self):
        for path in ("/home" + "/sam/code", "/Users" + "/sam", "-I/home" + "/sam", "/root" + "/.ssh", "C:\\users" + "\\sam"):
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

    def test_broken_link_is_reported(self):
        tracked = {"LICENSE", "docs/a.md", "docs/b/c.md"}
        good = "[a](../LICENSE#top) [b](b/) [c](https://example.com) [d](#here)\n[e]: b/c.md"
        self.assertEqual(broken_links("docs/a.md", good, tracked), [])
        for bad in ("[a](missing.md)", "[a]( ./missing.md )", "[a]: missing.md"):
            self.assertEqual(broken_links("docs/a.md", f"text\n{bad}", tracked), ["docs/a.md:2"])


if __name__ == "__main__":
    unittest.main()
