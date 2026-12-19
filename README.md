# pc-jojo（上々）

> 上々 (*jōjō*): "excellent, first-rate". Pei-Yi's agent skills.

Personal agent skills, packaged as a [Claude Code](https://code.claude.com) plugin marketplace.
Each folder under `plugins/` is one installable plugin; each plugin bundles one or more skills (`SKILL.md`).

## Plugins

| Plugin | Skills | What it does |
| --- | --- | --- |
| `learning` | `pc-powerup` | Turn what you learned in a session into transferable notes, filed by topic in `~/learning-notes/`. |

## Install

In Claude Code:

```
/plugin marketplace add peiyi-c/pc-jojo
/plugin install learning@pc-jojo
```

Update later with `/plugin marketplace update pc-jojo`.

### Use it in a team repository

Add to the team repository's `.claude/settings.json`, so teammates are offered the plugins when they trust the folder:

```json
{
  "extraKnownMarketplaces": {
    "pc-jojo": {
      "source": { "source": "github", "repo": "peiyi-c/pc-jojo" }
    }
  },
  "enabledPlugins": {
    "learning@pc-jojo": true
  }
}
```

### Use a skill elsewhere

`SKILL.md` follows the open Agent Skills format. To use a skill in claude.ai, zip its folder (for example `plugins/learning/skills/pc-powerup/`) and upload it under Settings → Capabilities → Skills.

## Layout

```
.claude-plugin/marketplace.json     # lists every plugin in this repo
plugins/<plugin>/
  .claude-plugin/plugin.json        # plugin name, version, description
  skills/<skill>/SKILL.md           # one folder per skill
templates/skill/SKILL.md            # starting point for a new skill
```

## Add a skill

1. Pick the plugin it belongs to, or create a new one: `plugins/<plugin>/.claude-plugin/plugin.json` and an entry in `.claude-plugin/marketplace.json`.
2. Copy `templates/skill/SKILL.md` to `plugins/<plugin>/skills/<skill-name>/SKILL.md`. The folder name and the `name:` field match.
3. Write the `description` as *when to use it*: it is what decides whether the skill triggers.
4. Bump `version` in that plugin's `plugin.json`, so installed copies update.

## Rules for this repo

- Write skills about **my own way of working** (checklists, processes, lessons learned), not general knowledge the model already has.
- No company names, internal systems, repositories, URLs, tickets or colleagues' names. Work-specific skills live in the work's own repositories.
- Start a skill from a task I have actually repeated, not from a category I might need.
# pc-jojo
