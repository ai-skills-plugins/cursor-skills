---
name: yp-cursor-cloud
description: Report a finished Cursor cloud agent task back to Waypoint with an HMAC-signed callback, which emits `cursor-sdk.agent.completed`. Use at the end of every cloud agent task whose prompt has a "Waypoint callback" block (tasks Waypoint started), even when the task failed or got blocked, or when the user asks to notify or report back to Waypoint.
---

# yp-cursor-cloud

Sends exactly one completion callback to Waypoint (`POST $WAYPOINT_URL/v1/hooks/cursor-sdk`). Waypoint verifies the signature and emits `cursor-sdk.agent.completed`, which listeners such as Discord or Teams turn into chat messages.

## Requirements (cloud env secrets)

| Env | Purpose |
|---|---|
| `WAYPOINT_URL` | Waypoint base URL, e.g. `https://waypoint.example.com` (no trailing path) |
| `WAYPOINT_CURSOR_SECRET` | Same value as Waypoint's `CURSOR_SDK_WEBHOOK_SECRET` |

Tools: `bash`, `curl`, `openssl` (`jq` optional). Never print or echo `WAYPOINT_CURSOR_SECRET`.

## When to run

- Run it last, after the task is done and any PR is pushed, so the PR URL can go in the callback.
- Run it **once** per task. If it fails, a retry with the same status is safe: Waypoint dedupes on the idempotency key.
- Run it even if the task failed (`failed`) or needs a human decision (`blocked`).

## Steps

1. Copy the ids from the prompt's **Waypoint callback** block: `Agent ID`, `Event ID`, `Delivery ID`, `Correlation ID`, and `Event` if present.
2. Pick a status: `success`, `failed`, or `blocked`.
3. Write a short plain-text summary (at most about 10 lines): what you found, what you changed, and how you verified it. If you need more room, write it to a file and use `--summary-file`.
4. Run the script, located in this skill's directory:

```bash
bash "<this-skill-dir>/scripts/notify-waypoint.sh" \
  --status success \
  --agent-id "bc-..." \
  --origin-event-id "..." \
  --delivery-id "..." \
  --correlation-id "..." \
  --origin-event "sentry.issue.created" \
  --summary "Fixed null check in checkout; added test; bun test green." \
  --pr-url "https://..." \
  --branch "fix/..." \
  --repo "https://..."
```

Leave out any optional flag you don't have a value for. Add `--dry-run` to print the body and signature without sending.

5. Check the exit code: 0 means Waypoint accepted the callback (HTTP 202, or 409 for a duplicate). Anything else: report the script's output in your final message.

## Without a Waypoint callback block

If the prompt has no Waypoint ids, ask the user whether to notify Waypoint. Only `--status`, `--summary`, and `--agent-id` are required; leave out the origin ids.
