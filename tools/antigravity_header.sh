#!/bin/sh
# strata-kit — SessionStart for Antigravity (agy), copied by tools/gen_antigravity_plugin.py into the plugin as
# hooks/antigravity_header.sh.
#
# Antigravity runs a plugin's hook in the plugin folder, hands it the session as JSON on stdin and reads JSON from
# stdout: {"injectSteps":[{"systemMessage":{"systemMessage":"<text>"}}]}. Plain text is refused. So: go to the
# workspace, let the kit's runner print the header (hooks/run.sh header — the same text every harness gets), and
# wrap it. No workspace on stdin, no header, or any failure → `{}` and exit 0: the hook never blocks a session and
# never prints the header of another folder.
# Which folder is the workspace: stdin names `cwd` and `workspacePaths`. `cwd` is not always the folder the session
# was started in — with an added folder (`--add-dir /vault`) it was the added one (measured 2026-12-11: cwd "/vault",
# workspacePaths ["/vault","/work"], and every session got the no-profile line). So the first of cwd and
# workspacePaths that holds .strata/profile.yaml is the workspace; when none does, cwd.
# POSIX sh only (cat, sed, tr, awk); no Python of its own. Checked under bash, dash and mawk (2026-12-11 review).
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
# The session's JSON comes on stdin. Read it with a two-second limit: a person or an agent who runs this script by
# hand gives it no input, and a plain `cat` would then wait for ever (measured 2026-12-11: a session ran the script
# from its shell and hung for five hours). The reader runs in the background so that it can be stopped; a
# background command's stdin is /dev/null in shells without job control (dash, ksh), so stdin is first copied to
# descriptor 3 and read from there.
IN=$( exec 3<&0; (cat <&3 & p=$!; (sleep 2; kill "$p") >/dev/null 2>&1 3<&- & wait "$p") 2>/dev/null )
CWD=$(printf '%s' "$IN" | sed -n 's/.*"cwd"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)
# workspacePaths: the array's body, one path per line (paths with a quote or a newline in them are not supported)
PATHS=$(printf '%s' "$IN" | tr '\n' ' ' | sed -n 's/.*"workspacePaths"[[:space:]]*:[[:space:]]*\[\([^]]*\)\].*/\1/p' \
  | sed -e 's/"[[:space:]]*,[[:space:]]*"/"\
"/g' | sed -e 's/^[[:space:]]*"//' -e 's/"[[:space:]]*$//')
WS=$(printf '%s\n%s\n' "$CWD" "$PATHS" | while IFS= read -r p; do
  if [ -n "$p" ] && [ -f "$p/.strata/profile.yaml" ]; then printf '%s\n' "$p"; break; fi
done)
[ -n "$WS" ] || WS=$CWD
if [ -z "$WS" ] || [ ! -d "$WS" ]; then printf '{}\n'; exit 0; fi
cd "$WS" || { printf '{}\n'; exit 0; }
TEXT=$(STRATA_HARNESS=antigravity sh "$HERE/run.sh" header 2>/dev/null </dev/null)
if [ -z "$TEXT" ]; then printf '{}\n'; exit 0; fi
TAB=$(printf '\t')
printf '{"injectSteps":[{"systemMessage":{"systemMessage":"'
# JSON string: backslash and quote escaped with sed (its replacement text means the same in every sed; awk's gsub
# does not: mawk and gawk read "\\\\" as one backslash), tabs written as \t, other control characters as spaces,
# lines joined with \n.
printf '%s\n' "$TEXT" | tr -d '\r' | tr '\001-\010\013\014\016-\037' ' ' \
  | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e "s/$TAB/\\\\t/g" \
  | awk 'BEGIN { ORS = "" } { if (NR > 1) print "\\n"; print }'
printf '"}}]}\n'
exit 0
