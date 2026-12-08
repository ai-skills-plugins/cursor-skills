---
name: issue-summary
description: Summarise issue encountered, root cause, solution, commands used from the current chat/session. Use when user says summarise issue, write up fix, postmortem, runbook, "what did we do", "recap commands", or asks for issue+solution+commands note.
disable-model-invocation: true
---

Recap session -> terse issue/solution/commands note. Only what happened. No invention.

## Rules

- Source = chat history, terminal output, diffs. Missing fact -> write `unknown`; never guess.
- Commands: verbatim, exact flags/paths. Only commands that mattered. Drop dead ends unless they rule out a cause.
- Mark each command `ok` / `failed` / `no effect` when known.
- Failed attempts -> one line in `Tried` w/ why failed.
- Secrets (tokens, keys, passwords, .env values) -> `<redacted>`. Never emit.
- Destructive/irreversible commands (`rm -rf`, `git reset --hard`, `DROP`, force push) -> flag `DESTRUCTIVE`.
- Quote errors exact, shortest identifying line.
- Cmds ordered as executed; fixed-order steps -> numbered list.
- Caveman voice: fragments, arrows (`X -> Y`), no filler.

## Decision gates

- Issue unresolved -> `Status: open`; fill `Next` instead of `Solution`.
- Multiple issues -> one section per issue, same template.
- User gives file path -> write there; else print in chat only. No new files unprompted.

## Output contract

Per issue:

```
## <issue title, <=8 words>
Symptom: <what broke; exact error>
- Cause: <root cause | unknown>
- Tried: <failed attempts + why, or omit>
- Solution: <what fixed, 1-3 lines>
- Commands:
1. `<cmd>` — <purpose> [ok|failed]
Status: fixed | open | workaround
Next: <only if open/workaround>
```

Nothing outside template. No intro/outro.
