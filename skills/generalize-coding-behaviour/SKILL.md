---
name: generalize-coding-behaviour
description: >
  Postmortem impl process: list what went wrong in order/steps, then generalize
  durable coding behaviour for future work. Use when user says
  /generalize-coding-behaviour, generalize coding behaviour, process lessons,
  what went wrong in the process, generalize misses, extract process anti-pattern,
  postmortem this session, or wants chat-history process waste turned into
  future coding rules (not a domain-specific how-to).
disable-model-invocation: true
---
Session/chat process waste -> miss list -> generalized future coding behaviour. Domain ticket detail dies in summary only.

## Scope

- Source = this chat first; else user-named transcript/plan/PR thread.
- Target = process (order, checkpoints, throwaway middle, premature artifacts, split passes). Not product bug autopsy unless process caused it.
- Output = behaviour rules agent can reuse across domains. Ban skill that only encodes one ticket's API/field names.

## Rules

- Reconstruct path taken vs final correct path. Name skippable middle steps.
- Each miss = wrong action + why waste + what should run instead (one line).
- Generalize: strip ticket nouns (endpoint names, field keys, file paths) -> durable do/don't. Keep mechanism (SoT lock, one unit, late artifacts, same-turn consumer break).
- Prefer 3–7 generalized behaviour bullets. Merge overlaps.
- Persist only if user asks: new/updated personal skill, project AGENTS/rule, or plan note. Else chat only. Ask path/name before write.
- Existing project rule already covers a generalized bullet -> cite it; do not duplicate into new skill.
- No impl/refactor from this skill alone unless user orders after.

## Decision gates

- No clear process miss (pure content typo / one-shot correct) -> say `no process lesson`; stop.
- Ambiguous which thread -> list candidates; ask; do not invent.
- User wants domain how-to skill instead -> refuse this shape; point them to write that skill separately.
- Generalization still ticket-bound after one pass -> cut specifics; if cannot, mark `too specific` and ask trim or drop.

## Output contract

Chat, this shape only:

```
## Process misses
- <wrong step> → waste: <why> → should: <correct step>
(or `none`)

## Future coding behaviour
- <durable imperative>
…

## Persist?
<chat only | ask: skill|AGENTS|other + suggested name>
```

No ticket walkthrough essay. No methodology lecture. Persist path only after user confirms.
