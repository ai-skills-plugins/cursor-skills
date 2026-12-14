---
name: init-agents-md
description: >-
  Create a lightweight AGENTS.md routing index that maps to lazy-loaded domain
  files only when needed, keeping new chats token-efficient. Use when asked to
  create a skill or workflow for AGENTS.md index routing, lazy-loaded domain
  docs, token-efficient project instructions, AGENTS.md / hub-and-spoke agent
  map, agent navigation docs, or init-agents-md.
disable-model-invocation: true
---
Thin `AGENTS.md` = route table. Domain detail → separate files. Open domain only on match. New chat stays cheap.

## Scope

- Default hub: repo-root `AGENTS.md` (not `AGENT.md`)
- Default domains: `docs/agent/<topic>.md`
- Always-on hard constraints → `.cursor/rules/*.mdc` (not hub dump)
- Multi-step recipes → Skills (not hub essays)
- Code = SoT. Docs ≠ code → trust code, note drift.

## Rules

### Hub (always load)

Keep ~80–150 lines. Index only:

1. Token discipline (top): hub → ≤ matching domain(s) → listed entry files. No broad scan. No load-all-domains.
2. One-line product intent
3. Boot path (file chain)
4. Route table: trigger/when → `docs/agent/<topic>.md`
5. Canonical entry files table: area → paths
6. Hard invariants (short)
7. Commands (from real scripts)

Drop from hub: domain essays, API catalogs, env encyclopedias, file-tree mirrors, changelog archaeology.

### Domain files (lazy)

One file per real seam. Omit empty stubs.

Minimal set (most apps):
- `architecture.md` — boot / runtime paths
- one extension-unit doc (plugins|modules|packages — whatever repo uses)
- `conventions.md` — toolchain, commands, non-goals

Add only if seam exists: inbound/auth edge; events/jobs/queues; outbound/integrations; admin/operator UI; env-config (split host vs modules).

Domain body slots (omit empty):
- When to read
- Mental model (≤10 lines)
- Entry points table
- Invariants / gotchas
- Do not
- Related links

Point at files. No type dumps. No duplicate long tables across domains.

### Token discipline (enforce)

- New chat: read hub only first.
- Task matches route → open that domain. Else stay on hub + entry files.
- Never preload all `docs/agent/*`.
- Hub must state the discipline; missing → agents pay twice (docs + scan).

## Decision gates

| Ask | Do |
|---|---|
| New / missing map | Scaffold hub + minimal real domains |
| Fat existing `AGENTS.md` | Split: keep index in hub; move domain prose → `docs/agent/*`; leave pointers |
| User names topics | Use those names; still no empty stubs |
| "Create skill/workflow for this pattern" | Emit Skill/Command that teaches hub+lazy domains (caveman); do not only chat-explain |
| Must-always rule | `.cursor/rules/` short constraint; hub stays navigation |
| Unknown architecture | Bounded gather only (manifest/README/rules → boot entry → one boundary file → env example). Stop when intent + boot + routes + 3–7 invariants fillable. No whole-tree scan |

## Workflow

1. Scope lock: hub path, domain root, topic set (minimal unless user named).
2. Gather map facts (bounded, read-only).
3. Write/overwrite hub per Hub rules.
4. Write each domain per Domain rules. Cross-link Related; no restated tables.
5. Cross-check: every hub route → file exists; every entry path exists (docs-only default; no invent paths).
6. Report paths + route set. Stop.

## Output contract

Emit/write only:
- `AGENTS.md` (thin index)
- `docs/agent/*.md` for chosen topics
- Optional: Skill/Command file if user asked for skill/workflow wrapper

Report: created/updated paths + when→domain map. No methodology restatement. No example dialogues.
