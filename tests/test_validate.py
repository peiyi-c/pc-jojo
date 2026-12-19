"""Tests for scripts/validate.py. Run: python3 -m unittest discover -s tests -v"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from validate import validate_repo  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_plugin(root: Path, name: str, version: str) -> None:
    write(
        root / "plugins" / name / ".claude-plugin" / "plugin.json",
        json.dumps({"name": name, "version": version, "description": "d"}),
    )
    write(
        root / "plugins" / name / "skills" / name / "SKILL.md",
        f"---\nname: {name}\ndescription: Use when testing.\n---\n\n# {name}\n",
    )


def write_marketplace(root: Path, entries: list) -> None:
    write(
        root / ".claude-plugin" / "marketplace.json",
        json.dumps({"name": "m", "owner": {"name": "o"}, "plugins": entries}),
    )


def make_repo(tmp: Path, plugins: dict) -> Path:
    """Build a minimal valid marketplace: plugins maps name -> version."""
    for name, version in plugins.items():
        write_plugin(tmp, name, version)
    write_marketplace(
        tmp, [{"name": n, "source": f"./plugins/{n}"} for n in plugins]
    )
    lines = [f"- `{n}` {v} (2026-12-19): First version." for n, v in plugins.items()]
    write(tmp / "CHANGELOG.md", "# Changelog\n\n" + "\n".join(lines) + "\n")
    return tmp


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def commit_all(root: Path, message: str) -> str:
    git(root, "add", "-A")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com",
        "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD")


class ValidateRepoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def assertError(self, errors, expected):
        self.assertTrue(
            any(expected in e for e in errors),
            f"expected an error containing {expected!r}, got {errors!r}",
        )

    def test_current_repo_is_valid(self):
        self.assertEqual(validate_repo(REPO_ROOT), [])

    def test_valid_minimal_repo(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        self.assertEqual(validate_repo(root), [])

    def test_unlisted_plugin_folder(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        write_plugin(root, "b", "0.1.0")
        self.assertError(validate_repo(root), "plugins/b is not listed in marketplace.json")

    def test_missing_source(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        write_marketplace(
            root,
            [{"name": "a", "source": "./plugins/a"},
             {"name": "missing", "source": "./plugins/missing"}],
        )
        self.assertError(validate_repo(root), "source ./plugins/missing not found")

    def test_plugin_name_mismatch(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        path = root / "plugins/a/.claude-plugin/plugin.json"
        data = json.loads(path.read_text())
        data["name"] = "x"
        path.write_text(json.dumps(data))
        self.assertError(
            validate_repo(root),
            "plugins/a/.claude-plugin/plugin.json name 'x' does not match 'a'",
        )

    def test_skill_name_mismatch(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        write(root / "plugins/a/skills/a/SKILL.md", "---\nname: y\n---\n")
        self.assertError(
            validate_repo(root),
            "plugins/a/skills/a/SKILL.md name 'y' does not match folder 'a'",
        )

    def test_two_skills_in_one_plugin(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        write(root / "plugins/a/skills/extra/SKILL.md", "---\nname: extra\n---\n")
        self.assertError(validate_repo(root), "plugins/a must hold exactly one skill")

    def test_skill_folder_differs_from_plugin(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        shutil.rmtree(root / "plugins/a/skills/a")
        write(root / "plugins/a/skills/other/SKILL.md", "---\nname: other\n---\n")
        self.assertError(
            validate_repo(root),
            "plugins/a/skills/other does not match plugin name 'a'",
        )

    def test_changed_plugin_with_lower_version(self):
        root = make_repo(self.tmp, {"a": "0.2.0"})
        with open(root / "CHANGELOG.md", "a", encoding="utf-8") as f:
            f.write("- `a` 0.1.0 (2026-12-18): Older.\n")
        git(root, "init", "-q")
        first = commit_all(root, "first")
        write(root / "plugins/a/skills/a/SKILL.md", "---\nname: a\n---\n\nChanged.\n")
        write_plugin_version(root, "a", "0.1.0")
        commit_all(root, "downgrade")
        self.assertError(
            validate_repo(root, base=first),
            f"a version 0.1.0 is not higher than 0.2.0 at {first}",
        )

    def test_bad_version(self):
        root = make_repo(self.tmp, {"a": "1.0"})
        self.assertError(validate_repo(root), "a version '1.0' is not semver")

    def test_changelog_missing_version(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        write(root / "CHANGELOG.md", "# Changelog\n")
        self.assertError(validate_repo(root), "CHANGELOG.md has no entry for `a` 0.1.0")

    def test_changed_plugin_without_version_bump(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        git(root, "init", "-q")
        first = commit_all(root, "first")
        write(root / "plugins/a/skills/a/SKILL.md", "---\nname: a\n---\n\nChanged.\n")
        commit_all(root, "change")
        self.assertError(
            validate_repo(root, base=first),
            f"a changed since {first} but version 0.1.0 was not bumped",
        )

    def test_changed_plugin_with_version_bump(self):
        root = make_repo(self.tmp, {"a": "0.1.0"})
        git(root, "init", "-q")
        first = commit_all(root, "first")
        write(root / "plugins/a/skills/a/SKILL.md", "---\nname: a\n---\n\nChanged.\n")
        write_plugin_version(root, "a", "0.1.1")
        with open(root / "CHANGELOG.md", "a", encoding="utf-8") as f:
            f.write("- `a` 0.1.1 (2026-12-19): Changed.\n")
        commit_all(root, "change")
        self.assertEqual(validate_repo(root, base=first), [])


def write_plugin_version(root: Path, name: str, version: str) -> None:
    path = root / "plugins" / name / ".claude-plugin" / "plugin.json"
    data = json.loads(path.read_text())
    data["version"] = version
    path.write_text(json.dumps(data))


if __name__ == "__main__":
    unittest.main()
