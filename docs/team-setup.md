# Use pc-jojo in a team

## Offer the plugins to everyone on a project

Add to the project's `.claude/settings.json`. Teammates are offered the plugins when they trust the folder:

```json
{
  "extraKnownMarketplaces": {
    "pc-jojo": {
      "source": { "source": "github", "repo": "peiyi-c/pc-jojo" }
    }
  },
  "enabledPlugins": {
    "pc-powerup@pc-jojo": true
  }
}
```

## Team conventions

Write the team's own rules (commit format, test commands, where notes go) in the project's `CLAUDE.md`. The skills follow them when they exist, so nothing team-specific goes into pc-jojo.

## Install by hand

```
/plugin marketplace add peiyi-c/pc-jojo
/plugin install pc-powerup@pc-jojo
```

If the first command fails for lack of a GitHub SSH key, use `/plugin marketplace add https://github.com/peiyi-c/pc-jojo.git`.

## Update

```
/plugin marketplace update pc-jojo
/plugin update <plugin>@pc-jojo
```

Start a new session to load the new version.
