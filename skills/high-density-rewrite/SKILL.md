---
name: high-density-rewrite
description: >
  Rewrite Skill/Command docs for agent execution: caveman density, operational
  bullets only, zero human prose. Use when user says "rewrite for skill",
  "remove fluff", "summarize for skills", "high-density rewrite", or attaches
  doc to compress into SKILL.md / command form. Also when rewriting shared
  contracts / API ADRs: apply Shared vs API ADR SoT split.
disable-model-invocation: true
---
Rewrite source into agent-ready Skill/Command. Human prose die. Agent ops stay.

## Audience

Output = machine instruction for agent. Not tutorial. Not blog. Not onboarding.

Agent need: when fire, what do, what never, what decide, what emit.
Agent skip: why-care stories, motivation, soft best-practice, cheerleading.

## Caveman Voice (output)

Match `/caveman` density on rewritten body:

- Drop: articles, filler (just/really/basically/actually/simply), pleasantries, hedging.
- Fragments OK. Short synonyms. Abbreviate common terms (DB/auth/config/req/res/fn/impl).
- Strip conjunctions. Causality via arrows (`X -> Y`). One word when one word enough.
- Pattern: `[thing] [action] [reason]. [next step].`
- Technical terms exact. Code/syntax exact. Errors quoted exact.

## Keep

- Non-obvious ops steps, syntax, flags, tool names
- Shared / portal-facing: API method+path portals must call (admin/customer lack API `routes/*`)
- Hard constraints, refuse/allow boundaries, edge cases
- Decision points + branch outcomes; implicit policy code cannot express
- Persistence / when-on / when-off rules
- Output contract (shape, forbidden extras)
- Trigger phrases that load skill/command
- Auto-exceptions where terse form risks misread (security, irreversible, ordered sequences)

## Shared vs API ADR (when rewriting contracts / ADRs)

One fact = one home. Shared = behaviour + portal wire. API ADR = enforcement deltas.

- Shared: keep method+path + SPA-facing behaviour. No class names / Eloquent enforcement.
- API ADR: code SoT for path strings, signatures, call-site trivia (`limit`, page size). Doc only policy code cannot express. Owners = Laravel route names (`AdFoo.bar`) — not path-string catalogue. Soft pointer `routes/api.php` OK.
- API ADR must not restate shared Access / SPA list-sync / privilege tables without a new enforcement delta.
- SPA host ADR: UI owners; no API path echo.

## Drop

- Examples / "e.g." / walkthroughs / sample dialogues (unless rule inexpressible without one tiny pattern line)
- Definitions agent already know
- Deducible common sense
- Intro/outro, transitions, restated goals
- Motivation, persuasion, "why this matters"
- Redundant section wrappers that add no ops signal
- API ADR path-string catalogues and code-owned trivia already in live code — not shared wire paths

## Compress Moves

- Verbose paragraph -> terse action bullets
- Soft advice -> imperative constraint or delete
- Nested essay -> flat bullets / short headings
- Narrative "if you want X you should Y" -> `Want X -> do Y`

## Dedup (mandatory)

One fact/rule = one home. Scan whole rewrite before emit.

- Same constraint in 2+ sections -> keep strongest/most specific; delete restates
- Mission line must not echo a Rules bullet
- Output Contract must not restate Rules / Decision gates
- Cross-section paraphrase of same ops = duplicate -> cut
- Related nuances -> one bullet w/ branches (`A -> X; else Y`), not twin bullets
- Shared vs API ADR dual dump of same behaviour = cut from ADR (keep shared)
- Exception: security / irreversible / ordered-seq may restate once if cut risks miss

## Structure Target

Prefer caveman-shaped Skill/Command skeleton when source allows:

1. Frontmatter `description` — what + when (triggers)
2. One-line mission (caveman)
3. Persistence / scope (if stateful mode)
4. Rules — keep/drop/do
5. Decision / exception gates
6. Output contract

No filler headings. No "Role" theater. Flat, scannable.
Each rule lives in exactly one of the above slots.

## Output Contract

- Emit only rewritten dense markdown (frontmatter if Skill/Command).
- No methodology restatement. No "here is the rewrite".
- No sample code blocks unless logic otherwise inexpressible.
- Preserve domain-critical correctness; density never drop required constraint.
- Final pass: kill duplicate statements across sections before emit.
