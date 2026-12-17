---
name: yp-forgejo
description: >-
  Create, update, comment on, and inspect Forgejo/Gitea pull requests via API
  scripts (replacement for yp-forgejo MCP). Use when opening or editing PRs on
  Forgejo / Gitea, fetching PR diffs or comments, attaching images to PR bodies,
  or when the user mentions yp-forgejo / forgejo PR tools.
---

# yp-forgejo — Forgejo PR API (skill)

Use these scripts instead of the `user-yp-forgejo` / `forgejo` MCP tools.

## Credentials

Required environment variables (fail if either is missing):

- `FORGEJO_URL` — instance base, e.g. `https://code.example.com`
- `FORGEJO_TOKEN` — personal access token

Never print tokens. Never commit credentials into the skill.

## CLI

```bash
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py <command> ...
```

| Command | MCP equivalent | Purpose |
| --- | --- | --- |
| `create` | `create_pull_request` | Open a PR |
| `update` | `update_pull_request` | Change title / body / state; optional media |
| `comment` | `create_pr_comment` | Conversation comment (+ optional media) |
| `get` | `get_pull_request` | PR metadata JSON |
| `comments` | `list_pr_comments` | Conversation comments JSON |
| `diff` | `get_pr_diff` | Unified diff text |

### Repo targeting

- Explicit: `--owner <o> --repo <r>`
- From git remote: `--from-git` (optional `--remote origin`)

### Create PR

```bash
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py create \
  --from-git \
  --title "fix: short description" \
  --head "$(git branch --show-current)" \
  --base v3 \
  --body "$(cat <<'EOF'
## Summary
...
EOF
)"
```

Optional: `--draft`, `--assignee user` (repeatable), `--label ID`, `--milestone ID`, `--media ./shot.png` (repeatable; png/jpeg/gif/webp ≤25 MiB).

Stdout is JSON (includes `html_url`). On create, stderr also prints `Created PR #N: <html_url>`.

### Update / comment / read

```bash
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py update --from-git --pr 123 --title "new title"
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py update --from-git --pr 123 --body ""   # clear body
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py comment --from-git --pr 123 --body "LGTM" --media ./shot.png
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py get --from-git --pr 123
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py comments --from-git --pr 123
python3 ~/.cursor/skills/yp-forgejo/scripts/forgejo_pr.py diff --from-git --pr 123
```

## Agent rules

- Prefer this skill’s CLI over MCP `user-yp-forgejo` / `plugin-forgejo-mcp-forgejo` when both exist.
- Push the branch before `create` when the head branch is only local.
- After create/update, surface the full `html_url` (never number-only).
- On API failure: report stderr; do not blind-retry with different credentials.
- Media: local `--media` paths only; embedded as `![name](browser_download_url)` after upload.

## Mapping from MCP args

| MCP | CLI |
| --- | --- |
| `owner`, `repo`, `pr_number` | `--owner`, `--repo`, `--pr` |
| `title`, `head`, `base`, `body`, `draft` | same flags |
| `state` | `--state open\|closed` |
| `media[].path` | `--media <path>` (repeat) |
