# Contributing

Thanks for improving pc-jojo. Every change reaches `main` through a pull request.

## What belongs here

- General ways of working: checklists, processes, lessons learned.
- Start a skill from a task you have actually repeated, not from a category you might need.
- Nothing company-specific: no company names, internal systems, URLs, tickets or colleagues' names. The repo and its history are public.
- Team-specific rules belong in that team's own repository, in its `CLAUDE.md`. Skills here follow them when they exist.

## Add or change a skill

- One plugin holds exactly one skill. The plugin folder, the skill folder and the `name:` in `SKILL.md` are the same name.
- New skill: copy `templates/skill/SKILL.md` to `plugins/<name>/skills/<name>/SKILL.md`, add `plugins/<name>/.claude-plugin/plugin.json`, and add an entry to `.claude-plugin/marketplace.json`.

## Write it for anyone

- No personal names; say "the user".
- Write the `description` as when to use the skill, in words anyone would say.
- Give every setting (a folder, a format) a default that the user's or the project's `CLAUDE.md` can override.

## Versions

Every change under `plugins/<name>/` bumps `version` in its `plugin.json` (semver):

- behaviour change for existing users → major
- new feature → minor
- fix → patch

and adds one line to `CHANGELOG.md`:

```
- `<plugin>` <version> (YYYY-MM-DD): <what changed>.
```

## Before you open a pull request

```
claude --plugin-dir plugins/<name>        # try the skill
python3 -m unittest discover -s tests     # test the checks
python3 scripts/validate.py --base origin/main
```

CI runs the same checks on every pull request.

## Review

Every pull request needs the code owner's approval. If you contribute from work, check that your employer allows contributions to outside open-source projects.
