#!/bin/zsh
set -euo pipefail

LABEL="ai.openai.multica-command-relay"
ISSUE_KEY="WENY-17"
REMOTE_NAME="origin"
RELAY_BRANCH="automation/multica-command-relay"
REPO_DIR="${1:-$PWD}"
INSTALL_DIR="$HOME/.local/libexec/multica-command-relay"
STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/multica-command-relay"
PLIST_DIR="$HOME/Library/LaunchAgents"
PLIST_PATH="$PLIST_DIR/${LABEL}.plist"
REMOTE_REF="refs/remotes/${REMOTE_NAME}/${RELAY_BRANCH}"

unset MULTICA_DAEMON_PORT 2>/dev/null || true

fail() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

[[ -d "$REPO_DIR" ]] || fail "repository directory does not exist: $REPO_DIR"
/usr/bin/git -C "$REPO_DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1 \
  || fail "not a Git checkout: $REPO_DIR"

MULTICA_BIN="$(command -v multica || true)"
[[ -n "$MULTICA_BIN" ]] || fail "multica CLI is not installed or not in PATH"

"$MULTICA_BIN" auth status >/dev/null \
  || fail "Multica CLI is not authenticated; run: multica login"
"$MULTICA_BIN" issue get "$ISSUE_KEY" >/dev/null \
  || fail "cannot read Multica controller issue $ISSUE_KEY"

/usr/bin/git -C "$REPO_DIR" fetch --quiet "$REMOTE_NAME" \
  "${RELAY_BRANCH}:${REMOTE_REF}"

mkdir -p "$INSTALL_DIR" "$STATE_DIR" "$PLIST_DIR"
/usr/bin/git -C "$REPO_DIR" show \
  "${REMOTE_REF}:automation/multica_relay/relay_once.sh" \
  > "$INSTALL_DIR/relay_once.sh"
chmod 700 "$INSTALL_DIR/relay_once.sh"

touch "$STATE_DIR/relay.log" "$STATE_DIR/relay.err" "$STATE_DIR/sent_ids.txt"
chmod 700 "$STATE_DIR"
chmod 600 "$STATE_DIR/relay.log" "$STATE_DIR/relay.err" "$STATE_DIR/sent_ids.txt"

xml_escape() {
  printf '%s' "$1" | /usr/bin/sed \
    -e 's/&/\&amp;/g' \
    -e 's/</\&lt;/g' \
    -e 's/>/\&gt;/g' \
    -e 's/"/\&quot;/g' \
    -e "s/'/\&apos;/g"
}

REPO_XML="$(xml_escape "$REPO_DIR")"
SCRIPT_XML="$(xml_escape "$INSTALL_DIR/relay_once.sh")"
LOG_XML="$(xml_escape "$STATE_DIR/relay.log")"
ERR_XML="$(xml_escape "$STATE_DIR/relay.err")"
PATH_XML="$(xml_escape "/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin")"

cat > "$PLIST_PATH" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>${LABEL}</string>

  <key>ProgramArguments</key>
  <array>
    <string>/bin/zsh</string>
    <string>${SCRIPT_XML}</string>
  </array>

  <key>WorkingDirectory</key>
  <string>${REPO_XML}</string>

  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key>
    <string>${PATH_XML}</string>
    <key>MULTICA_RELAY_REPO</key>
    <string>${REPO_XML}</string>
    <key>MULTICA_RELAY_REMOTE</key>
    <string>${REMOTE_NAME}</string>
    <key>MULTICA_RELAY_BRANCH</key>
    <string>${RELAY_BRANCH}</string>
    <key>MULTICA_RELAY_ISSUE_KEY</key>
    <string>${ISSUE_KEY}</string>
  </dict>

  <key>RunAtLoad</key>
  <true/>
  <key>StartInterval</key>
  <integer>30</integer>
  <key>ProcessType</key>
  <string>Background</string>
  <key>ThrottleInterval</key>
  <integer>10</integer>

  <key>StandardOutPath</key>
  <string>${LOG_XML}</string>
  <key>StandardErrorPath</key>
  <string>${ERR_XML}</string>
</dict>
</plist>
PLIST

/usr/bin/plutil -lint "$PLIST_PATH" >/dev/null

# A disabled placeholder command is present initially, so this verifies the
# installation without posting anything to Multica.
MULTICA_RELAY_REPO="$REPO_DIR" \
MULTICA_RELAY_REMOTE="$REMOTE_NAME" \
MULTICA_RELAY_BRANCH="$RELAY_BRANCH" \
MULTICA_RELAY_ISSUE_KEY="$ISSUE_KEY" \
  "$INSTALL_DIR/relay_once.sh"

DOMAIN="gui/$(id -u)"
/bin/launchctl bootout "$DOMAIN" "$PLIST_PATH" >/dev/null 2>&1 || true
/bin/launchctl bootstrap "$DOMAIN" "$PLIST_PATH"
/bin/launchctl enable "$DOMAIN/$LABEL"
/bin/launchctl kickstart -k "$DOMAIN/$LABEL"

printf '\nMultica command relay installed.\n'
printf 'Issue: %s\n' "$ISSUE_KEY"
printf 'Branch: %s\n' "$RELAY_BRANCH"
printf 'Polling interval: 30 seconds\n'
printf 'Log: %s\n' "$STATE_DIR/relay.log"
printf 'Errors: %s\n' "$STATE_DIR/relay.err"
printf '\nStatus command:\n  launchctl print %s/%s\n' "$DOMAIN" "$LABEL"
