---
name: pc-powerup
description: '"Power-up" learning notes. Use when the user says "pc-powerup", "powerup", or asks to note what they learned in this session. Drafts transferable notes for the questions they pick, shows them for approval, then files them by topic in a learning-notes folder (default ~/learning-notes/).'
---

# pc-powerup: add learning notes from this session 🍄

Notes live in the notes folder: the folder the user's or the project's `CLAUDE.md` names for learning notes, or `~/learning-notes/` when none does. If the folder or its `README.md` does not exist yet, create them in step 5. The folder holds:
- `README.md`: index of topics, with one line per entry (`- <title> · YYYY-MM-DD`).
- `topics/<topic>.md`: one file per topic (e.g. `clean-code.md`, `logging.md`, `web-and-apis.md`, `symfony.md`).

## Steps

1. **Scope.** I'll briefly say which questions or knowledge from this session to collect (e.g. "the part about log levels and the HTTP stuff"). Cover only that. If I didn't say, list the candidate concepts from the session and ask me to pick before drafting.
2. **Read** `README.md` and the topic files that might fit, so you don't duplicate. If a concept already exists, propose extending that entry instead of a new one.
3. **Draft** each note, transferable: the general idea with small generic examples (`ServiceA`, `item-1`, `partner.example`). Never include company names, repos, file paths, ticket numbers, internal URLs, or colleagues' names. Format:

```
## YYYY-MM-DD · <general concept name>

**Concept:** one sentence.

**Explanation:** plain language, short.

**Example:** a small generic code snippet.

**Tips / Trade-offs / Watch out:** only when useful.

**Look up:** related terms to search.

---
```

4. **Preview and wait.** Show me every drafted note in full, with the topic file it goes into (existing, or a proposed new topic with its name). Ask: "Add these?" **Do not write anything until I confirm.** Apply any edits I ask for and show the changed note again if the change is big.
5. **Write** after my OK: append each note to the bottom of its topic file. For a new topic, create `topics/<kebab-name>.md` starting with `# <Topic title>`, a one-line description, and `---`. Then update `README.md`: add the entry line under its topic heading (add a `### [Topic](topics/<file>.md)` heading for a new topic).
6. **Confirm** in one or two lines which entries went where.
