#!/bin/zsh
set -euo pipefail

LABEL="ai.openai.multica-command-relay"
PLIST_PATH="$HOME/Library/LaunchAgents/${LABEL}.plist"
INSTALL_DIR="$HOME/.local/libexec/multica-command-relay"
STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/multica-command-relay"
DOMAIN="gui/$(id -u)"
PURGE_STATE="${1:-}"

/bin/launchctl bootout "$DOMAIN" "$PLIST_PATH" >/dev/null 2>&1 || true
rm -f "$PLIST_PATH"
rm -rf "$INSTALL_DIR"

if [[ "$PURGE_STATE" == "--purge-state" ]]; then
  rm -rf "$STATE_DIR"
  printf 'Relay, LaunchAgent, and local send history removed.\n'
else
  printf 'Relay and LaunchAgent removed. Local send history preserved at:\n%s\n' "$STATE_DIR"
fi
