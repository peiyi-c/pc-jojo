# pc-jojo（上々）

Pei-Yi's agent skills, as a [Claude Code](https://code.claude.com) plugin marketplace.

## Install

```
/plugin marketplace add peiyi-c/pc-jojo
/plugin install pc-powerup@pc-jojo
```

## Add a skill

Copy `templates/skill/SKILL.md` to `plugins/<plugin>/skills/<name>/SKILL.md`, then bump `version` in that plugin's `plugin.json`. A new plugin also needs an entry in `.claude-plugin/marketplace.json`.
