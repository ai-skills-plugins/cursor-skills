---
description: Refine prompt; write active plan to ai-agent/plans or deferred lock to ai-agent/future-plans.
disable-model-invocation: true
---
- Investigate: current state + requirements.
- **MANDATORY FIRST:** Clarify missing/ambiguous. One question at a time; wait answer. Prefer single-select radio + `Other`.
- **Contract first (AGENTS Pre-impl):** lock req/res vs existing SoT before plan body. Underspecified return -> SoT home; multi-home -> `Option A`/`Option B` + wait. Ban parallel keys. Dump/`generated/response/` = post-shape only.
- Create plan only after critical clarifications resolved.
- Homes (host `ai-agent/README.md`):
  - Active wave handoff -> `ai-agent/plans/YYYYMMDD-<slug>.md`
  - Decided; impl deferred -> `ai-agent/future-plans/YYYYMMDD-<slug>.md` (locked intent + out-of-scope + why deferred; ban CP/green noise)
  - Ban `ai-agent/implementations/`; ban top-level `plans/` / `implementations/`
- Commit: default no. Multi-PR shared SoT -> may commit; delete plan in last PR. Shipped -> delete. Durable locks -> ADR/`docs/shared`.
- Wave end w/ deferred remainder -> extract slim `future-plans/` file; delete completed plan. `# Status: Completed. To be Deleted.` -> delete; no archive.
- Checkpoints: one complete feature each = route + Action + tests (atomic-commit). No unrelated actions in one CP. Structural prep = own CP before feature work.
- After each approved CP: commit that step, then continue. Stop between CPs for user eval.
- New plan file top headers (before title/body):
  ```
  Created: YYYY-MM-DD HH:mm
  Completed Checkpoint: X, YYYY-MM-DD HH:mm
  ```
  Fill `Created` now; `Completed Checkpoint` = `—` until done.
- DO NOT update `task.md`.
- DO NOT change code.
