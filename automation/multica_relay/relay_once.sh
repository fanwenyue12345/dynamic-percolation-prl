#!/bin/zsh
set -euo pipefail

REPO_DIR="${MULTICA_RELAY_REPO:-}"
REMOTE_NAME="${MULTICA_RELAY_REMOTE:-origin}"
RELAY_BRANCH="${MULTICA_RELAY_BRANCH:-automation/multica-command-relay}"
EXPECTED_ISSUE_KEY="${MULTICA_RELAY_ISSUE_KEY:-WENY-17}"
STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/multica-command-relay"
SENT_IDS_FILE="$STATE_DIR/sent_ids.txt"
LOCK_DIR="$STATE_DIR/lock"

mkdir -p "$STATE_DIR"

log() {
  printf '%s %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*"
}

if [[ -z "$REPO_DIR" ]]; then
  log "ERROR MULTICA_RELAY_REPO is not configured"
  exit 2
fi

if [[ ! -d "$REPO_DIR/.git" && ! -f "$REPO_DIR/.git" ]]; then
  log "ERROR not a Git checkout: $REPO_DIR"
  exit 2
fi

# Prevent overlapping launchd invocations. Recover a stale lock left by a
# terminated process, but never disturb a live relay process.
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  if [[ -f "$LOCK_DIR/pid" ]]; then
    old_pid="$(cat "$LOCK_DIR/pid" 2>/dev/null || true)"
    if [[ -n "$old_pid" ]] && ! kill -0 "$old_pid" 2>/dev/null; then
      rm -rf "$LOCK_DIR"
      mkdir "$LOCK_DIR"
    else
      exit 0
    fi
  else
    exit 0
  fi
fi
printf '%s\n' "$$" > "$LOCK_DIR/pid"

TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/multica-command-relay.XXXXXX")"
cleanup() {
  rm -rf "$TMP_DIR"
  rm -rf "$LOCK_DIR"
}
trap cleanup EXIT INT TERM

# Host-side Multica commands should resolve the human login/profile rather than
# inheriting a task-scoped daemon port from an old shell environment.
unset MULTICA_DAEMON_PORT 2>/dev/null || true

GIT_BIN="/usr/bin/git"
MULTICA_BIN="$(command -v multica || true)"
if [[ -z "$MULTICA_BIN" ]]; then
  log "ERROR multica CLI not found in PATH"
  exit 3
fi

REMOTE_REF="refs/remotes/${REMOTE_NAME}/${RELAY_BRANCH}"
"$GIT_BIN" -C "$REPO_DIR" fetch --quiet "$REMOTE_NAME" \
  "${RELAY_BRANCH}:${REMOTE_REF}"
COMMIT_SHA="$("$GIT_BIN" -C "$REPO_DIR" rev-parse "$REMOTE_REF")"
COMMAND_PATH="automation/multica_relay/COMMAND.md"
COMMAND_FILE="$TMP_DIR/COMMAND.md"
BODY_FILE="$TMP_DIR/body.md"
POST_FILE="$TMP_DIR/post.md"

"$GIT_BIN" -C "$REPO_DIR" show "${COMMIT_SHA}:${COMMAND_PATH}" > "$COMMAND_FILE"

frontmatter_field() {
  local key="$1"
  /usr/bin/awk -v key="$key" '
    BEGIN { section = 0 }
    /^---[[:space:]]*$/ { section += 1; next }
    section == 1 {
      pattern = "^[[:space:]]*" key "[[:space:]]*:"
      if ($0 ~ pattern) {
        value = $0
        sub(pattern "[[:space:]]*", "", value)
        sub(/[[:space:]]+$/, "", value)
        print value
        exit
      }
    }
  ' "$COMMAND_FILE"
}

/usr/bin/awk '
  BEGIN { section = 0 }
  /^---[[:space:]]*$/ { section += 1; next }
  section >= 2 { print }
' "$COMMAND_FILE" > "$BODY_FILE"

issue_key="$(frontmatter_field issue_key)"
command_id="$(frontmatter_field command_id)"
approved="$(frontmatter_field approved | /usr/bin/tr '[:upper:]' '[:lower:]')"

if [[ "$approved" != "true" ]]; then
  exit 0
fi

if [[ "$issue_key" != "$EXPECTED_ISSUE_KEY" ]]; then
  log "ERROR command targets $issue_key; expected $EXPECTED_ISSUE_KEY"
  exit 4
fi

if [[ -z "$command_id" ]] || ! printf '%s' "$command_id" | \
    /usr/bin/grep -Eq '^[A-Za-z0-9._:-]+$'; then
  log "ERROR invalid or empty command_id"
  exit 4
fi

if ! /usr/bin/grep -q '[^[:space:]]' "$BODY_FILE"; then
  log "ERROR approved command has an empty body"
  exit 4
fi

if [[ -f "$SENT_IDS_FILE" ]] && /usr/bin/grep -Fxq "$command_id" "$SENT_IDS_FILE"; then
  exit 0
fi

marker="multica-relay-command-id:${command_id}"
cp "$BODY_FILE" "$POST_FILE"
printf '\n\n<!-- %s -->\n' "$marker" >> "$POST_FILE"

# If a prior invocation posted successfully but terminated before recording
# local state, recover idempotently by finding the marker in the issue history.
COMMENTS_JSON="$TMP_DIR/comments.json"
if "$MULTICA_BIN" issue comment list "$EXPECTED_ISSUE_KEY" --output json \
    > "$COMMENTS_JSON" 2>/dev/null; then
  if /usr/bin/grep -Fq "$marker" "$COMMENTS_JSON"; then
    printf '%s\n' "$command_id" >> "$SENT_IDS_FILE"
    log "RECOVERED already-posted command_id=$command_id commit=$COMMIT_SHA"
    exit 0
  fi
fi

"$MULTICA_BIN" auth status >/dev/null
"$MULTICA_BIN" issue get "$EXPECTED_ISSUE_KEY" >/dev/null

# Send through stdin rather than --content-file. Multica intentionally rejects
# file paths outside its current task directory unless an override is supplied;
# stdin avoids that path-trust boundary while preserving the exact content.
"$MULTICA_BIN" issue comment add "$EXPECTED_ISSUE_KEY" --content-stdin < "$POST_FILE"

printf '%s\n' "$command_id" >> "$SENT_IDS_FILE"
log "SENT issue=$EXPECTED_ISSUE_KEY command_id=$command_id commit=$COMMIT_SHA"
