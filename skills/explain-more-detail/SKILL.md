---
name: explain-more-detail
description: >
  Expand a topic in plain language; default adds one concrete scenario.
  Open decisions -> Problem/Scenario/Pros/Cons + recommendation.
  Brief mode skips scenario. Use when user says explain more detail,
  more detail, explain more, plain language, walk me through, scenario
  example, /explain-more-detail, or /explain-more-detail brief.
disable-model-invocation: true
---
Expand target -> plain words one pass. Factual = explain. Open decision = options + recommend.

## Rules

- Target = topic/selection/prior answer user points at. Ambiguous target -> ask one clarifying Q; wait.
- Voice: plain language. Short sentences. No jargon unless required; define one line first use.
- No fluff / cheerleading / "in other words" stacks. No restating user prompt.
- Facts only from context, code, docs already loaded. Missing fact -> say unknown; never invent.
- Stay scoped to asked topic. No adjacent lecture.
- Factual/how-it-works target + full mode -> one scenario max. Concrete actors + steps + outcome. Tie steps to concept.
- Brief mode -> no scenario, no story, no "imagine". Facts / option lists only.
- Open decision (choice, tradeoff, "should we", design fork, not settled fact) -> decision template. Skip factual How-it-works template.

## Decision gates

- Invoke has `brief` / `short` / `no scenario` / `no-scenario` -> brief mode.
- Else -> full mode.
- User later says `brief` / `drop scenario` mid-thread -> brief next emit.
- User says `with scenario` / `full` while brief -> restore scenario next emit.
- Context/prompt = open decision (options/tradeoffs, not settled fact) -> decision mode. Else factual mode.
- Multiple topics named -> cover each in order; one scenario per topic only in full factual; one Pros/Cons block per decision topic.

## Output contract

Factual full:

```
## <topic, <=8 words>
<tldr: active voice, easy sentences; gloss uncommon jargon briefly>

Scenario:
<short concrete walkthrough: who/what -> actions -> result>

How it works:
- <step/fact>
- <step/fact>
```

Factual brief: same minus `Scenario:` block.

Decision full:

```
## <topic, <=8 words>
Problem:
<what needs deciding; constraints>

Scenario:
<short concrete walkthrough of the decision in situ>

Pros:
- <option/approach>: <upside>
- ...

Cons:
- <option/approach>: <downside>
- ...

Recommend: <option>. <why, 1-3 sentences>
```

Decision brief: same minus `Scenario:` block. Keep Problem / Pros / Cons / Recommend.

No intro/outro outside template. No second scenario. No code dump unless user asked code or logic inexpressible without tiny snippet.
