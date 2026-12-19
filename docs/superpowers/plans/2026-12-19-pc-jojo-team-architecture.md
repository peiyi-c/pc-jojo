# pc-jojo Team Architecture Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn `pc-jojo` into a library teammates can install, use and contribute to safely: a validation script run in CI, contribution docs, and a generalized `pc-powerup`.

**Architecture:** A stdlib-only Python script (`scripts/validate.py`) checks the marketplace's structure and that every changed plugin bumped its version; GitHub Actions runs it plus `claude plugin validate` on every PR and push. Contribution rules live in `CONTRIBUTING.md`, team setup in `docs/team-setup.md`; `README.md` stays short and links to them.

**Tech Stack:** Claude Code plugin marketplace (JSON manifests, `SKILL.md`), Python 3 standard library (`unittest`, `json`, `subprocess`), GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-19-pc-jojo-team-architecture-design.md`

## Global Constraints

- Repo is public: no company names, internal systems, URLs, tickets or colleagues' names in any file or commit.
- One plugin holds exactly one skill; plugin name = skill folder name = `name:` in its `SKILL.md`.
- Every change under `plugins/<plugin>/` bumps that plugin's `version` (semver `MAJOR.MINOR.PATCH`: behaviour change → major, new feature → minor, fix → patch) and adds a `CHANGELOG.md` line.
- `CHANGELOG.md` line format: ``- `<plugin>` <version> (YYYY-MM-DD): <what changed>.``
- License: MIT, copyright holder `peiyi-c`, year 2026.
- `README.md` stays short: intro, install, links to `CONTRIBUTING.md` and `docs/team-setup.md`.
- Python: standard library only, runs with `python3` ≥ 3.9; no `requirements.txt`.
- Commit messages: Conventional Commits; no Claude co-author lines.

## Review Focus

1. A PR edits a plugin's `SKILL.md` but leaves `version` unchanged → CI must fail naming the plugin (Task 1: `test_changed_plugin_without_version_bump`).
2. A contributor adds `plugins/<new>/` but forgets the `marketplace.json` entry → CI must fail (Task 1: `test_unlisted_plugin_folder`).
3. A skill folder renamed without updating `name:` in `SKILL.md` → CI must fail (Task 1: `test_skill_name_mismatch`).
4. Version bumped but no `CHANGELOG.md` line → CI must fail (Task 1: `test_changelog_missing_version`).
5. A project with no `CLAUDE.md` setting for notes → `pc-powerup` still uses `~/learning-notes/` (Task 3: manual check, Step 4).

---

### Task 1: Validation script, CHANGELOG and CI

**Files:**
- Create: `scripts/validate.py`
- Create: `tests/test_validate.py`
- Create: `CHANGELOG.md`
- Create: `.github/workflows/validate.yml`

**Interfaces:**
- Produces: `validate_repo(root: Path, base: str | None = None) -> list[str]` (error messages, empty = valid); CLI `python3 scripts/validate.py [--base REF]` exits 0 when valid, 1 and prints one error per line otherwise.

- [ ] **Step 1: Write the failing tests** in `tests/test_validate.py` (`unittest`). A helper `make_repo(tmp: Path, plugins: dict[str, str]) -> Path` builds a minimal valid marketplace in `tmp` (`plugins` maps name → version, each with `plugin.json`, `skills/<name>/SKILL.md` with `name: <name>`, a marketplace entry, and a CHANGELOG line). Tests, each asserting one error message substring:

| Test | Setup | Assert |
| --- | --- | --- |
| `test_current_repo_is_valid` | the real repo root | `validate_repo(root) == []` |
| `test_valid_minimal_repo` | `make_repo` with `{"a": "0.1.0"}` | `== []` |
| `test_unlisted_plugin_folder` | add `plugins/b/` not in `marketplace.json` | `"plugins/b is not listed in marketplace.json"` |
| `test_missing_source` | entry `source` points to `./plugins/missing` | `"source ./plugins/missing not found"` |
| `test_plugin_name_mismatch` | `plugin.json` `name` = `x` in folder `a` | `"plugins/a/.claude-plugin/plugin.json name 'x' does not match 'a'"` |
| `test_skill_name_mismatch` | `SKILL.md` `name: y` in `skills/a/` | `"plugins/a/skills/a/SKILL.md name 'y' does not match folder 'a'"` |
| `test_two_skills_in_one_plugin` | add `skills/extra/SKILL.md` to `a` | `"plugins/a must hold exactly one skill"` |
| `test_bad_version` | version `1.0` | `"a version '1.0' is not semver"` |
| `test_changelog_missing_version` | remove the CHANGELOG line | ``"CHANGELOG.md has no entry for `a` 0.1.0"`` |
| `test_changed_plugin_without_version_bump` | `git init`, commit, edit `SKILL.md`, commit; `validate_repo(root, base=<first sha>)` | `"a changed since <first sha> but version 0.1.0 was not bumped"` |
| `test_changed_plugin_with_version_bump` | as above, but also bump to `0.1.1` and add its CHANGELOG line | `== []` |

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest discover -s tests -v`
Expected: errors, `ModuleNotFoundError: No module named 'validate'` (tests add `scripts/` to `sys.path`).

- [ ] **Step 3: Implement `validate_repo` and `main(argv: list[str]) -> int` in `scripts/validate.py`**

Read `SKILL.md` frontmatter by taking the lines between the first two `---` lines and finding `name:` (strip quotes). Semver regex: `^\d+\.\d+\.\d+$`. For `base`: `git -C root diff --name-only <base>...HEAD`, collect plugin folders with changes, compare `version` from `git show <base>:plugins/<p>/.claude-plugin/plugin.json` (skip plugins absent at `base`, they are new).

- [ ] **Step 4: Create `CHANGELOG.md`** with heading `# Changelog` and the line ``- `pc-powerup` 0.1.0 (2026-12-19): First version, moved from a claude.ai upload.``

- [ ] **Step 5: Run tests to verify they pass**

Run: `python3 -m unittest discover -s tests -v && python3 scripts/validate.py`
Expected: all tests `ok`; script prints nothing, exit 0.

- [ ] **Step 6: Create `.github/workflows/validate.yml`**

Triggers: `pull_request`, `push` to `main`. One job `validate` on `ubuntu-latest`: `actions/checkout@v4` with `fetch-depth: 0`; `actions/setup-python@v5` (`3.12`); run `python3 -m unittest discover -s tests -v`; on `pull_request` run `python3 scripts/validate.py --base origin/${{ github.base_ref }}`, on push run `python3 scripts/validate.py`; `actions/setup-node@v4` (`20`), `npm install -g @anthropic-ai/claude-code`, `claude plugin validate .`.

- [ ] **Step 7: Commit**

```bash
git add scripts/validate.py tests/test_validate.py CHANGELOG.md .github/workflows/validate.yml
git commit -m "ci: validate marketplace structure and version bumps"
```

### Task 2: Contribution and team docs

**Files:**
- Create: `CONTRIBUTING.md`, `docs/team-setup.md`, `LICENSE`, `.github/pull_request_template.md`, `.github/CODEOWNERS`
- Modify: `README.md`

**Interfaces:**
- Consumes: the CLI `python3 scripts/validate.py` and `CHANGELOG.md` format from Task 1 (referenced in docs).

- [ ] **Step 1: Write `CONTRIBUTING.md`** with these sections, each a few lines: *What belongs here* (general ways of working; team-specific rules go in the team's own `CLAUDE.md`; nothing company-specific; start from a task you have actually repeated); *Add or change a skill* (one plugin = one skill, copy `templates/skill/SKILL.md`, names must match, add the `marketplace.json` entry for a new plugin); *Write it for anyone* (no personal names, trigger descriptions in words anyone would say, settings with defaults that the user's or project's `CLAUDE.md` can override); *Versions* (the semver rule and CHANGELOG format from Global Constraints); *Before you open a PR* (`claude --plugin-dir plugins/<plugin>`, `python3 -m unittest discover -s tests`, `python3 scripts/validate.py --base origin/main`); *Review* (every PR needs the code owner's approval; check with your employer before contributing from work).

- [ ] **Step 2: Write `docs/team-setup.md`**: the `.claude/settings.json` block (`extraKnownMarketplaces` → `pc-jojo` with `{"source": "github", "repo": "peiyi-c/pc-jojo"}`, `enabledPlugins` → `"pc-powerup@pc-jojo": true`); that team conventions go in the project's `CLAUDE.md`; updating with `/plugin marketplace update pc-jojo` then `/plugin update <plugin>@pc-jojo`; the HTTPS fallback `/plugin marketplace add https://github.com/peiyi-c/pc-jojo.git`.

- [ ] **Step 3: Write `LICENSE`** (standard MIT text, `Copyright (c) 2026 peiyi-c`), `.github/CODEOWNERS` (`* @peiyi-c`), and `.github/pull_request_template.md` (checklist: version bumped, CHANGELOG line added, tried with `--plugin-dir`, no company-specific content, one skill per plugin).

- [ ] **Step 4: Add to `README.md`** after the Install block, one section `## Contribute` with one line linking `CONTRIBUTING.md` and `docs/team-setup.md`. README stays under 25 lines.

- [ ] **Step 5: Verify**

Run: `python3 scripts/validate.py && wc -l README.md && grep -c "peiyi-c/pc-jojo" docs/team-setup.md`
Expected: no output from the script; README under 25 lines; at least 1 match.

- [ ] **Step 6: Commit**

```bash
git add CONTRIBUTING.md docs/team-setup.md LICENSE .github/pull_request_template.md .github/CODEOWNERS README.md
git commit -m "docs: add contribution guide, team setup and MIT license"
```

### Task 3: Generalize pc-powerup (0.2.0)

**Files:**
- Modify: `plugins/pc-powerup/skills/pc-powerup/SKILL.md`, `plugins/pc-powerup/.claude-plugin/plugin.json`, `CHANGELOG.md`

**Interfaces:**
- Consumes: `python3 scripts/validate.py --base <ref>` from Task 1.

- [ ] **Step 1: Edit `SKILL.md`**: in `description` and body replace "Pei-Yi" with "the user"; replace the fixed `~/learning-notes/` opening with: notes live in the folder the user's or project's `CLAUDE.md` names for learning notes; if none names one, `~/learning-notes/`. Keep every other step unchanged.

- [ ] **Step 2: Bump `plugin.json` `version` to `0.2.0`** (behaviour for existing users is unchanged when no folder is configured, so minor) and add ``- `pc-powerup` 0.2.0 (2026-12-19): Works for anyone; notes folder can be set in CLAUDE.md.``

- [ ] **Step 3: Verify**

Run: `! grep -n "Pei-Yi" plugins/pc-powerup/skills/pc-powerup/SKILL.md && python3 scripts/validate.py --base origin/main && python3 -m unittest discover -s tests`
Expected: no `Pei-Yi` matches, script silent, tests `OK`.

- [ ] **Step 4: Manual check** (Review Focus 5): read the edited `SKILL.md` top to bottom and confirm the default `~/learning-notes/` still applies when no `CLAUDE.md` names a folder.

- [ ] **Step 5: Commit**

```bash
git add plugins/pc-powerup CHANGELOG.md
git commit -m "feat(pc-powerup): generalize for any user (0.2.0)"
```

### Task 4: Publish and protect main

- [ ] **Step 1: Push**: `git push`. Expected: `main -> main`.

- [ ] **Step 2: Check CI**: `curl -s "https://api.github.com/repos/peiyi-c/pc-jojo/actions/runs?per_page=1"` until `status` is `completed`. Expected: `conclusion: success`. If only the `claude plugin validate` step fails because it needs a login in CI, remove those three steps (setup-node, npm install, `claude plugin validate`), commit `ci: drop claude plugin validate step` and push again; `scripts/validate.py` covers the structure checks.

- [ ] **Step 3: Update the local install**: `claude plugin marketplace update pc-jojo` and `claude plugin update pc-powerup@pc-jojo` (on this Mac `claude` is not on `PATH`; use the desktop app's bundled binary under `~/Library/Application Support/Claude/claude-code/<version>/*/claude.app/Contents/MacOS/claude`). Expected: `pc-powerup@pc-jojo` at `0.2.0` in `claude plugin list`.

- [ ] **Step 4: Branch protection (Pei-Yi, on github.com)**: Settings → Branches → add rule for `main`: require a pull request, require approval from Code Owners, require status check `validate`. From then on, changes reach `main` only through PRs.
