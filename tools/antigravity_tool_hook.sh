#!/bin/sh
# strata-kit — Antigravity PostToolUse hook, copied by tools/gen_antigravity_plugin.py into the plugin as
# hooks/antigravity_tool_hook.sh.
#
# Antigravity runs a hook in the plugin folder, gives it the event as JSON on stdin and expects JSON back. After a
# shell command (toolCall.name run_command) the event carries the command line and a result that begins
# "Command exited with code N." (read with a logging hook, agy 1.5.28, 2026-12-12). This hands the event to the kit's
# runner, which records a test, check or build with its outcome in the workspace's .strata/local/verify/, and
# answers {} whatever happens: the hook never blocks a session and never adds to its context.
# POSIX sh only.
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
STRATA_HARNESS=antigravity sh "$HERE/run.sh" tool-hook >/dev/null 2>&1
printf '{}\n'
exit 0
