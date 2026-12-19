#!/usr/bin/env python3
"""Check the pc-jojo marketplace: structure, names, versions and changelog.

Usage: python3 scripts/validate.py [--base REF]

With --base, every plugin changed since REF must have bumped its version.
Prints one error per line and exits 1 when anything is wrong.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def skill_name(skill_md: Path) -> Optional[str]:
    """Return the `name:` from a SKILL.md frontmatter, or None."""
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            return None
        if line.startswith("name:"):
            return line[len("name:"):].strip().strip("'\"")
    return None


def semver_key(version: str) -> tuple:
    return tuple(int(part) for part in version.split("."))


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True
    )


def check_plugin(root: Path, name: str, errors: list) -> Optional[str]:
    """Check one plugin folder; return its version when readable."""
    folder = root / "plugins" / name
    manifest = folder / ".claude-plugin" / "plugin.json"
    rel_manifest = f"plugins/{name}/.claude-plugin/plugin.json"
    if not manifest.is_file():
        errors.append(f"{rel_manifest} is missing")
        return None
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{rel_manifest} is not valid JSON: {exc}")
        return None
    if data.get("name") != name:
        errors.append(f"{rel_manifest} name {data.get('name')!r} does not match {name!r}")

    skills = sorted(p.parent for p in folder.glob("skills/*/SKILL.md"))
    if len(skills) != 1:
        errors.append(f"plugins/{name} must hold exactly one skill, found {len(skills)}")
    for skill in skills:
        if skill.name != name:
            errors.append(
                f"plugins/{name}/skills/{skill.name} does not match plugin name {name!r}"
            )
        found = skill_name(skill / "SKILL.md")
        if found != skill.name:
            errors.append(
                f"plugins/{name}/skills/{skill.name}/SKILL.md name {found!r} "
                f"does not match folder {skill.name!r}"
            )

    version = data.get("version")
    if not isinstance(version, str) or not SEMVER.match(version):
        errors.append(f"{name} version {version!r} is not semver")
        return None
    return version


def check_bumps(root: Path, base: str, versions: dict, errors: list) -> None:
    diff = git(root, "diff", "--name-only", f"{base}...HEAD")
    if diff.returncode != 0:
        errors.append(f"cannot diff against {base}: {diff.stderr.strip()}")
        return
    changed = {
        parts[1]
        for parts in (line.split("/") for line in diff.stdout.splitlines())
        if len(parts) > 2 and parts[0] == "plugins"
    }
    for name in sorted(changed & versions.keys()):
        old = git(root, "show", f"{base}:plugins/{name}/.claude-plugin/plugin.json")
        if old.returncode != 0:
            continue  # new plugin since base
        try:
            old_version = json.loads(old.stdout).get("version")
        except json.JSONDecodeError:
            continue
        new_version = versions[name]
        if old_version == new_version:
            errors.append(
                f"{name} changed since {base} but version {new_version} was not bumped"
            )
        elif isinstance(old_version, str) and SEMVER.match(old_version) \
                and semver_key(new_version) < semver_key(old_version):
            errors.append(
                f"{name} version {new_version} is not higher than {old_version} at {base}"
            )


def validate_repo(root: Path, base: Optional[str] = None) -> list:
    root = Path(root)
    errors: list = []
    marketplace = root / ".claude-plugin" / "marketplace.json"
    try:
        entries = json.loads(marketplace.read_text(encoding="utf-8"))["plugins"]
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        return [f".claude-plugin/marketplace.json is unreadable: {exc}"]

    listed = set()
    for entry in entries:
        source = entry.get("source", "")
        name = entry.get("name")
        if not (root / source).is_dir():
            errors.append(f"source {source} not found")
            continue
        listed.add(Path(source).name)
        if Path(source).name != name:
            errors.append(f"marketplace entry {name!r} points to {source}")

    folders = sorted(p.name for p in (root / "plugins").iterdir() if p.is_dir()) \
        if (root / "plugins").is_dir() else []
    for folder in folders:
        if folder not in listed:
            errors.append(f"plugins/{folder} is not listed in marketplace.json")

    versions = {}
    for name in sorted(listed):
        version = check_plugin(root, name, errors)
        if version:
            versions[name] = version

    changelog_path = root / "CHANGELOG.md"
    changelog = changelog_path.read_text(encoding="utf-8") if changelog_path.is_file() else ""
    for name, version in versions.items():
        if f"`{name}` {version} " not in changelog:
            errors.append(f"CHANGELOG.md has no entry for `{name}` {version}")

    if base:
        check_bumps(root, base, versions, errors)
    return errors


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", help="git ref to compare plugin versions against")
    args = parser.parse_args(argv)
    errors = validate_repo(Path(__file__).resolve().parent.parent, args.base)
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
