# Multica command relay

This directory provides a local macOS relay from the GitHub branch
`automation/multica-command-relay` to the Multica controller issue `WENY-17`
(`PRL Program Controller — Advance to Next Scientific Gate`).

The relay is deliberately approval-gated. It posts a command only when
`COMMAND.md` contains all of the following:

- `issue_key: WENY-17`
- a new, non-empty `command_id`
- `approved: true`
- a non-empty Markdown body

Each command ID is sent at most once. The local state is stored outside the
repository under `~/.local/state/multica-command-relay/`. The Multica login
token is never copied into GitHub or into this repository; the relay uses the
already authenticated local `multica` CLI.

## One-time installation on macOS

Run this from the local `dynamic-percolation-prl` checkout:

```bash
cd /path/to/dynamic-percolation-prl && \
  git fetch origin automation/multica-command-relay:refs/remotes/origin/automation/multica-command-relay && \
  git show origin/automation/multica-command-relay:automation/multica_relay/install_macos.sh | \
  /bin/zsh -s -- "$(pwd)"
```

The installer creates a LaunchAgent that checks for an approved command every
30 seconds. The screen may turn off, but the Mac must remain awake for a local
relay to run.

## Logs and status

```bash
tail -f ~/.local/state/multica-command-relay/relay.log
tail -f ~/.local/state/multica-command-relay/relay.err
launchctl print gui/$(id -u)/ai.openai.multica-command-relay
```

## Manual single check

```bash
~/.local/libexec/multica-command-relay/relay_once.sh
```

## Uninstall

```bash
cd /path/to/dynamic-percolation-prl && \
  git fetch origin automation/multica-command-relay:refs/remotes/origin/automation/multica-command-relay && \
  git show origin/automation/multica-command-relay:automation/multica_relay/uninstall_macos.sh | \
  /bin/zsh
```

Uninstalling removes the LaunchAgent and executable but preserves the local
send history unless `--purge-state` is supplied.
