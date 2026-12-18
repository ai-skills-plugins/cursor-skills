#!/usr/bin/env bash
# Send one HMAC-signed completion callback to Waypoint (POST /v1/hooks/cursor-sdk).
# Env: WAYPOINT_URL, WAYPOINT_CURSOR_SECRET. See ../SKILL.md for usage.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: notify-waypoint.sh --status success|failed|blocked --agent-id ID
                          (--summary TEXT | --summary-file PATH)
                          [--run-id ID] [--origin-event-id ID] [--delivery-id ID]
                          [--correlation-id ID] [--origin-event NAME]
                          [--pr-url URL] [--branch NAME] [--repo URL] [--dry-run]
EOF
}

die() {
  echo "notify-waypoint: $*" >&2
  exit 2
}

status="" summary="" summary_file="" agent_id="" run_id=""
origin_event_id="" delivery_id="" correlation_id="" origin_event=""
pr_url="" branch="" repo="" dry_run=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --status) status="${2-}"; shift 2 ;;
    --summary) summary="${2-}"; shift 2 ;;
    --summary-file) summary_file="${2-}"; shift 2 ;;
    --agent-id) agent_id="${2-}"; shift 2 ;;
    --run-id) run_id="${2-}"; shift 2 ;;
    --origin-event-id) origin_event_id="${2-}"; shift 2 ;;
    --delivery-id) delivery_id="${2-}"; shift 2 ;;
    --correlation-id) correlation_id="${2-}"; shift 2 ;;
    --origin-event) origin_event="${2-}"; shift 2 ;;
    --pr-url) pr_url="${2-}"; shift 2 ;;
    --branch) branch="${2-}"; shift 2 ;;
    --repo) repo="${2-}"; shift 2 ;;
    --dry-run) dry_run=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; die "unknown argument: $1" ;;
  esac
done

case "$status" in
  success|failed|blocked) ;;
  *) die "--status must be success, failed, or blocked" ;;
esac
[[ -n "$agent_id" ]] || die "--agent-id is required"
if [[ -n "$summary_file" ]]; then
  [[ -r "$summary_file" ]] || die "cannot read --summary-file: $summary_file"
  summary="$(cat "$summary_file")"
fi
[[ -n "$summary" ]] || die "--summary or --summary-file is required"

secret="${WAYPOINT_CURSOR_SECRET:-}"
base_url="${WAYPOINT_URL:-}"
if [[ $dry_run -eq 0 ]]; then
  [[ -n "$base_url" ]] || die "WAYPOINT_URL is not set"
  [[ -n "$secret" ]] || die "WAYPOINT_CURSOR_SECRET is not set"
fi
command -v openssl >/dev/null || die "openssl is required"

finished_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

# JSON string literal (with quotes) for $1; drops control chars other than \n \r \t.
json_str() {
  local s="$1"
  s="${s//\\/\\\\}"
  s="${s//\"/\\\"}"
  s="${s//$'\n'/\\n}"
  s="${s//$'\r'/\\r}"
  s="${s//$'\t'/\\t}"
  s="$(printf '%s' "$s" | LC_ALL=C tr -d '\000-\010\013\014\016-\037')"
  printf '"%s"' "$s"
}

build_body_jq() {
  jq -cn \
    --arg status "$status" --arg summary "$summary" --arg agentId "$agent_id" \
    --arg runId "$run_id" --arg eventId "$origin_event_id" \
    --arg deliveryId "$delivery_id" --arg correlationId "$correlation_id" \
    --arg event "$origin_event" --arg prUrl "$pr_url" --arg branch "$branch" \
    --arg repo "$repo" --arg finishedAt "$finished_at" '
    def nz: if . == "" then null else . end;
    ({ eventId: ($eventId | nz), deliveryId: ($deliveryId | nz),
       correlationId: ($correlationId | nz), event: ($event | nz) }
      | with_entries(select(.value != null))) as $origin
    | { status: $status, summary: $summary, agentId: $agentId,
        runId: ($runId | nz),
        origin: (if ($origin | length) > 0 then $origin else null end),
        prUrl: ($prUrl | nz), branch: ($branch | nz), repo: ($repo | nz),
        finishedAt: $finishedAt }
    | with_entries(select(.value != null))'
}

build_body_printf() {
  local body origin=""
  add_origin() {
    [[ -n "$2" ]] || return 0
    [[ -n "$origin" ]] && origin+=","
    origin+="\"$1\":$(json_str "$2")"
  }
  add_origin eventId "$origin_event_id"
  add_origin deliveryId "$delivery_id"
  add_origin correlationId "$correlation_id"
  add_origin event "$origin_event"

  body="{\"status\":$(json_str "$status"),\"summary\":$(json_str "$summary"),\"agentId\":$(json_str "$agent_id")"
  [[ -n "$run_id" ]] && body+=",\"runId\":$(json_str "$run_id")"
  [[ -n "$origin" ]] && body+=",\"origin\":{$origin}"
  [[ -n "$pr_url" ]] && body+=",\"prUrl\":$(json_str "$pr_url")"
  [[ -n "$branch" ]] && body+=",\"branch\":$(json_str "$branch")"
  [[ -n "$repo" ]] && body+=",\"repo\":$(json_str "$repo")"
  body+=",\"finishedAt\":$(json_str "$finished_at")}"
  printf '%s' "$body"
}

if command -v jq >/dev/null; then
  body="$(build_body_jq)"
else
  body="$(build_body_printf)"
fi

body_file="$(mktemp)"
response_file="$(mktemp)"
trap 'rm -f "$body_file" "$response_file"' EXIT
printf '%s' "$body" >"$body_file"

signature="$(openssl dgst -sha256 -hmac "$secret" <"$body_file" | awk '{print $NF}')"
idempotency_key="${agent_id}:${origin_event_id:-none}:${status}"
url="${base_url%/}/v1/hooks/cursor-sdk"

if [[ $dry_run -eq 1 ]]; then
  echo "mode: dry-run (no request sent)"
  echo "url: $url"
  echo "idempotency-key: $idempotency_key"
  echo "x-waypoint-signature: $signature"
  echo "body: $body"
  exit 0
fi

http_code="$(curl -sS -o "$response_file" -w '%{http_code}' \
  -X POST "$url" \
  -H 'content-type: application/json' \
  -H "idempotency-key: $idempotency_key" \
  -H "x-waypoint-signature: $signature" \
  --data-binary "@$body_file")" || die "request to $url failed"

echo "waypoint: HTTP $http_code"
cat "$response_file"
echo

case "$http_code" in
  2??|409) exit 0 ;;
  *) exit 1 ;;
esac
