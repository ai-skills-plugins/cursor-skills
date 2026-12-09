---
name: explain-more-detail
description: >
  Expand a topic in plain language; default adds one concrete scenario.
  Brief mode skips scenario. Use when user says explain more detail,
  more detail, explain more, plain language, walk me through, scenario
  example, /explain-more-detail, or /explain-more-detail brief.
disable-model-invocation: true
---
Expand target topic -> plain words humans grasp in one pass. Scenario on by default.

## Rules

- Target = topic/selection/prior answer user points at. Ambiguous target -> ask one clarifying Q; wait.
- Voice: plain language. Short sentences. No jargon unless term required; then define in one line first use.
- No fluff / cheerleading / "in other words" stacks. No restating user prompt.
- Facts only from context, code, docs already loaded. Missing fact -> say unknown; never invent.
- One scenario max when scenario mode on. Concrete actors + steps + outcome. Tie each step to the concept.
- Brief mode -> no scenario, no story, no "imagine". Facts + how-it-works only.
- Stay scoped to asked topic. No adjacent lecture.

## Decision gates

- Invoke has `brief` / `short` / `no scenario` / `no-scenario` -> brief mode.
- Else -> full mode (include scenario).
- User later says `brief` / `drop scenario` mid-thread -> switch brief for next emit.
- User says `with scenario` / `full` while in brief -> restore scenario for next emit.
- Multiple topics named -> cover each in order; one scenario per topic only in full mode.

## Output contract

Full:

```
## <topic, <=8 words>
<tldr: active voice, easy sentences; gloss uncommon jargon briefly>

Scenario:
<short concrete walkthrough: who/what -> actions -> result>

How it works:
- <step/fact>
- <step/fact>
```

Brief: same minus `Scenario:` block.

No intro/outro outside template. No second scenario. No code dump unless user asked code or logic inexpressible without tiny snippet.
