---
name: list-agent-commands
description: >
  Inventory agent slash commands (and optional skills): name, purpose, brief
  output. Use when user says list commands, list agent commands, what commands,
  show slash commands, /list-agent-commands, or asks what agent commands do.
disable-model-invocation: true
---
Scan local command/skill defs -> emit name + purpose + brief output. Dense. No fluff.

## Rules

- Default SoT: `~/.cursor/commands/*.md` -> slash cmds. Stem = invoke name (`plan.md` -> `/plan`).
- User asks `skills` / `all` / `skills too` -> also scan `~/.cursor/skills/*/SKILL.md` (skip `.system`, empty). Skill invoke = `/<name>` from frontmatter `name` or dir name.
- Workspace has `.cursor/commands/` or `.cursor/skills/` -> add `project` section after user/global. Same parse rules.
- Never invent purpose/output. Read file; missing field -> `(none)`.
- Purpose = YAML `description` (collapse whitespace; keep <=1–2 short lines).
- Brief output = Output contract summary if present; else one-line mission / first imperative under `#`/body; else `(none)`. Cap ~20 words.
- Sort alpha within each section. Dedup same invoke across homes -> keep closest (project > user).
- Filter arg (`matching X` / `only X`) -> keep entries whose name or purpose matches X (case-insensitive).
- No full body dump. No examples. No methodology. No "here is the list" intro.

## Decision gates

- Bare invoke / `commands` -> commands only.
- `skills` -> skills only.
- `all` -> commands then skills.
- Filter present -> filter after scope pick.
- Path missing / unreadable -> note once under that section; continue.

## Output contract

```
## Commands (<n>)
- `/<name>` — <purpose>
  out: <brief output | (none)>

## Skills (<n>)   # only if skills/all
- `/<name>` — <purpose>
  out: <brief output | (none)>

## Project (<n>)  # only if workspace .cursor cmds/skills found
- `/<name>` [cmd|skill] — <purpose>
  out: <brief output | (none)>
```

Omit empty sections. No outro.
