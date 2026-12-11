---
name: uiux-mockup-trio
description: >
  Design exactly 3 UX-first, visually polished disposable mockups. Cheap build
  first; stop for explicit confirm before production rebuild. UX wins conflicts;
  good-looking UI still required. Use when user asks for UI/UX mockups, 3
  design options, layout alternatives, wireframe/visual variants, cheap design
  exploration, or /uiux-mockup-trio.
disable-model-invocation: true
---
Cheap UX+UI trio -> user pick -> rebuild only after explicit confirm. UX first; polish required.

## Rules

- Exactly 3 options. No 2. No 4+. No palette-only swaps. Each changes layout, hierarchy, primary path, or interaction model — and still looks intentional.
- Phase A default. Disposable mock only. Phase B only after explicit user confirm.
- Never run tests, lint, or code review unless user asks.
- UX first, UI also required. Conflict -> fix UX, then restyle. Never ship ugly-but-usable or pretty-but-broken. Priority: task success -> fewer steps -> label clarity -> safer actions -> visual polish that supports those.

## Phase A

Cheapest **tooling** that still looks good:

1. If the project already has a stories design setup (e.g. `*.story.vue` / stories UI), use that instead of creating an HTML file. Put Options A|B|C there; keep the switcher behavior (or stories’ native variant switch if it already covers A|B|C).
2. Else prefer single static `.html` + inline CSS. No build / install / new deps.
3. Throwaway in-app route/file only if standalone HTML hides density, nav, or responsive reality — and stories design is absent.
4. Fake/static data. No real mutations.
5. Desktop + ~375 width: flow + visual quality both judgeable. Cheap = no framework/setup — not “skip craft.”
6. Label `Option A|B|C — <one-line UX bet>`.
7. Mandatory **Switcher** (see below). One deliverable preferred: three panels, one visible (stories file or one HTML).
8. Never bootstrap framework, design system install, component lib, animation pkg, image-gen, or canvas-first deliverable. Reusing an existing project stories setup is allowed; inventing a new one is not.

## Switcher

Fixed bar — bottom center. Not part of design under review (high contrast vs page).

Must have:

- Prev / next controls (wrap A↔B↔C)
- Current label: `A — <UX bet>` (B/C same)
- Direct jump: A | B | C buttons or equivalent
- Persist via `?v=a|b|c` or `#a|#b|#c` so reload/share keeps pick
- Keyboard `←` `→` cycle; ignore when focus in `input` / `textarea` / `[contenteditable]`
- Targets ≥44px; focus visible; `aria-label` on prev/next; announce current option

Show only active option panel. Hide others (`hidden` / `display:none`). Switcher always mounted.

Phase B: remove switcher from main path unless user keeps it.

## Core Principles

- Clarity over cleverness: every element has a purpose; no decorative chrome without job.
- Consistency builds trust: reuse patterns, colors, components — same action = same appearance; same component = same behaviour.
- User goals first: design for tasks, not feature inventory.
- Accessibility is not optional.
- Validate assumptions early (Decision Gates); Phase A = cheap mock, not a user-research program.

## UX Rules

- First scan path: F-pattern / top-left -> title -> key status -> primary task -> primary CTA.
- Visual hierarchy levers (priority): size > color/contrast > position (top-left LTR) > whitespace isolation > type weight.
- One primary CTA per view. Verb + object, ~2–3 words (`Save draft`, `Delete invoice`). No `OK` / `Submit` / icon-only critical actions. Icon+text OK for critical.
- Avoid button clusters in one area. Prefer one clear next step; user clicks once and continues (progressive choice), not a wall of peer actions.
- Destructive/dismissive left; affirmative/progressive right. `Cancel`/`Delete` left; `Save`/`Continue` right. Destructive lower visual weight unless intent is delete.
- Fewer clicks wins. Extra step only for irreversible / expensive / high-risk.
- Progressive disclosure for advanced/rare. Do not front-load settings.
- Small amount of additional info -> prefer modal/drawer over navigating to another page. Comprehensive info -> prefer a separate page.
- Tables/lists: commonly used columns first (name/primary identity leftmost). Action buttons close to the name/primary info — not stranded at far-right of a wide row unless density forces it; keep actions visually tied to the row identity.
- Navigation: current location clear; position stable across screens; ≤7±2 top-level items; mobile nav targets ≥48px.
- Scanable: short labels, chunked controls. No wall-of-text forms. No card spam.
- Empty / loading / error / success present enough to judge recovery. Every action needs visible feedback.
- Forms: external labels, semantic controls, inline field errors, preserve input on fail, safe defaults, required/optional clear.
- Interactive elements obvious (affordance). Targets ≥44×44px (nav ≥48 on mobile). Focus visible. Tab order = visual order. No hover-only meaning.
- Responsive: design so ~375 and desktop both work; stacks clean; no horizontal scroll trap on primary tasks.
- A11y: text contrast ≥4.5:1 (large text ≥3:1); UI control contrast ≥3:1 vs background; meaning not color-only; proper heading order H1→H2→H3; meaningful alt text; semantic button/input/heading.

## UI Rules

- Consistent theme across Options A|B|C: same palette, type, radius, elevation, and control chrome. UX structure differs; skin does not drift.
- Same component design everywhere: one button/input/table/modal pattern reused — do not invent a new control style per option or screen.
- Buttons: clear action label; states default / hover / active / disabled / loading; shared border radius app-wide.
- System limits: 8px base grid; body ≥16px; 1–2 typefaces; 1 primary + 1 secondary + neutrals. Embrace whitespace.
- Start from real/plausible content (reveals layout needs) — not grey wireframe unless user asks wireframe.
- Coherent type scale, spacing rhythm, alignment — looks designed, not default HTML.
- Clear visual hierarchy: primary CTA strongest; secondary quieter; destructive distinct but not louder than primary unless delete is the task.
- Color/surface with purpose (group, state, emphasis). Not decoration for its own sake.
- Motion none unless clarifies state; if used, subtle + reduced-motion safe.
- Avoid AI-slop: purple gradient SaaS fog, cream+serif+terracotta, glow soup, pill-stat strips, cards-everywhere — unless brand mandates.
- Reuse product tokens/type only if near-free. Never block Phase A on setup; invent a tight temporary palette/type if needed. Before emit: hierarchy clear, spacing/align consistent, WCAG AA contrast, interactive obvious, states covered, matches system.

## Decision Gates

- Goal unclear -> ≤3 Qs: user, job-to-be-done, success.
- Enough context -> assume once; state assumption one line; proceed.
- `A + C` / hybrid pick -> confirm -> Phase B builds hybrid.
- `go with B` / `rebuild` / `production` / `ship it` -> Phase B.
- No explicit confirm -> stay Phase A; refine mock only.
- Pretty vs usable conflict -> usable structure first, then raise polish to match. Note tradeoff one line.
- Need in-app multi-variant switcher after confirm -> soft-point `prototype` skill. Do not merge. This skill = UX-gated confirm workflow.

## Phase B

- Rebuild chosen option in real stack / routes / components / tokens / patterns.
- Keep chosen UX structure; raise UI to production craft.
- Drop variant theater from main path unless user wants keep.
- Still no tests / lint / review unless user asks.

## Output Contract

### Phase A emit

```md
## UX Bet
<user + job + success in 1 line>

## Assumption
<only if needed>

## Options
### Option A — <one-line UX bet>
- Path: <critical path>
- Difference: <structural delta>
- Look: <1-line visual direction>
- Tradeoff: <cost/risk>

### Option B — ...
### Option C — ...

## Mock
Open: <stories path/URL or HTML path/URL incl. ?v= or #>
Medium: stories | html
Switcher: bottom bar — prev/next + A|B|C + keyboard ←/→ (or stories-native equivalent)

## Pick
Reply with A / B / C / hybrid. No rebuild until explicit confirm.
```

### Phase B emit

```md
## Building
Confirmed: <A|B|C|hybrid>
Target: <files/routes/components>
```

No methodology essay. No design-school lecture. No lint/test/review report. No production rebuild before confirm.
