---
name: consensus-approach
description: >
  Dual-model validate + consensus on best approach. Bins decisions ≥90% vs <90%
  consensus, each with recommended solution; plain summary; Mermaid flowchart when
  it clarifies. Optional decision log via show-me-your-work. Use when user says
  /consensus-approach, validate approach with another model, reach consensus,
  dual-model consensus, or wants ≥90% / <90% consensus split.
disable-model-invocation: true
---
Dual-model validate approach -> consensus bins + recommended solution. Plain summary. Flowchart only if clarifies.

## Rules

- Parent drafts approach set: options considered, preferred pick, constraints, open risks. No implement yet.
- Spawn one validator subagent (`Task`, `generalPurpose` unless domain demands else). Model = **different family** from parent (Claude/GPT/Gemini/Grok/Composer/…). User names model -> that slug if listed; else pick listed slug other family. Omit invalid slug retry-guess.
- Validator input = problem + constraints + parent options + preferred. Validator returns: pick, confidence 0–100, agree/disagree per decision, alt + why-not, blockers.
- Consensus pass: parent reconciles with validator. Same pick + strong align -> high %. Conflict / weak align / missing evidence -> low %. One % per decision. Never fake ≥90%.
- Threshold: **≥90%** vs **<90%**. Both bins list every decision that lands there; each line = decision + recommended solution. Empty bin -> `none`.
- Summary: short plain words. Smart non-specialist gets it one pass. No jargon dump.
- Flowchart: only when branches / order help. Mermaid flowchart in chat. Else skip. Read `/visualize` before drawing.
- Decision log: **only if user asks** to record. Then load `/show-me-your-work`; that skill owns format/path/audit. Do not invent parallel log schema. Do not auto-write log.
- No code/impl from this skill alone. Consensus output first; wait user before build unless user already ordered implement-after.

## Decision gates

- No clear decision surface (pure fact lookup) -> skip skill; answer direct.
- Validator fails / no other-family model available -> say blocked; emit parent-only draft marked `unvalidated`; no fake consensus %.
- Irreconcilable split after one reconcile pass -> put under `<90%`; recommended = parent pick **or** safer default; flag `models disagree`; ask user which to lock.
- User overrides a bin/recommendation -> lock override; if logging on, append superseding row via show-me-your-work.

## Output contract

Chat, this shape only:

```
## Summary
<2–5 plain sentences>

## Consensus ≥90%
- <decision> → <recommended solution>
(or `none`)

## Consensus <90%
- <decision> → <recommended solution> [(models disagree | weak evidence | …)]
(or `none`)

## Models
parent: <family/slug> | validator: <family/slug>

## Flowchart
<mermaid flowchart or omit section>
```

No methodology lecture. No duplicate restatement of bins in Summary. Log path only if show-me-your-work ran.
