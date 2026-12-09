---
name: save-plan
description: >
  Persist the current Cursor plan as markdown under the project
  ai-agent/plans/. Use when user says save plan, persist plan,
  /save-plan, "write plan to ai-agent", or archive the active Plan-mode
  plan into the repo.
disable-model-invocation: true
---
Copy active Cursor plan -> `<project>/ai-agent/plans/<file>.md`. Stop after write.

## Resolve project root

1. Prefer git toplevel (`git rev-parse --show-toplevel`) when inside repo.
2. Else workspace root.
3. Never write under `~/.cursor` unless that path is the real project root.

## Resolve current plan (first hit wins)

1. User gave path / attached `.plan.md` / named slug -> that file.
2. This chat already created/updated a plan -> that path (CreatePlan / plan URI / cited `~/.cursor/plans/*`).
3. Else newest `~/.cursor/plans/*.plan.md` by mtime whose `name`/`overview`/H1 matches this chat topic.
4. Else newest `~/.cursor/plans/*.plan.md` by mtime.
5. No file + plan body only in chat -> synthesize markdown from chat (same body shape as Cursor plan). Missing source -> stop; ask which plan.

Do not invent plan content.

## Rules

- Dest dir: `<project-root>/ai-agent/plans/`. `mkdir -p` if absent.
- Source = full file when path known. Keep YAML frontmatter (`name`, `overview`, `todos`). Drop only Cursor-private fields if present and useless (`isProject` OK to keep).
- Filename: `YYYY-MM-DD-<kebab-from-frontmatter-name-or-stem>.md`. Stem = source basename minus trailing `_<hex>` and `.plan` suffix. Date = today local.
- Collision: existing file identical content -> no write; report path. Different content -> write `YYYY-MM-DD-<kebab>-2.md` (increment). Never silent overwrite.
- Secrets in plan -> leave as-is only if already in source; do not add new secrets.
- No git commit/push unless user asks after.

## Decision gates

- Ambiguous multiple plans match topic equally -> list paths + `name`; ask; do not write.
- User says filename/title override -> use that basename (still `.md` under `ai-agent/plans/`).
- User says overwrite -> replace named file; only then.

## Output contract

Chat only:

```
Saved: <absolute-or-repo-relative-path>
Source: <plan source path | chat>
```

No plan body dump. No intro/outro.
