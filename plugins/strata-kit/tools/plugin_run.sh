#!/bin/sh
# strata-kit plugin runner (DEC-2026-12-09-08) — copied by tools/gen_claude_plugin.py into the plugin as hooks/run.sh.
#
#   sh <plugin>/hooks/run.sh header        SessionStart: the strata header (prepares the kit's Python on first run)
#   sh <plugin>/hooks/run.sh pre-compact   PreCompact: snapshot this session's active file (never blocks)
#   sh <plugin>/hooks/run.sh tool-hook     after a shell command: when it ran tests, a check or a build, append the
#                                          outcome to the project's evidence file (never blocks, never prints)
#   sh <plugin>/hooks/run.sh mcp           the knowledge-base MCP server (stdio)
#   sh <plugin>/hooks/run.sh sync          make the kit's Python environment now (foreground)
#   sh <plugin>/hooks/run.sh where         print the engine root, the python and where it came from
#   sh <plugin>/hooks/run.sh exec ARGS…    run the kit's python with ARGS (makes the environment first when needed)
#
# Engine: $STRATA_KIT when set (a developer clone), else the plugin's own root (the folder above this script).
# Python, in this order:
#   1. STRATA_PYTHON — the person's own choice, used as it is
#   2. the kit's own environment — a developer clone's <STRATA_KIT>/.venv, else ~/.strata/runtime/<id>, a virtual
#      environment made by the person's uv from the bundled uv.lock (<id> = checksum of pyproject.toml + uv.lock;
#      -embed when STRATA_KB_EMBED is set)
#   3. nothing — the header says how to install uv or set STRATA_PYTHON, and exits 0
# Never touched: system Python, global or user pip, PATH, shell rc files, uv's default python. uv may download a
# Python into its own store when none fits (uv's normal behaviour, never registered as the default). The plugin folder
# is never written. Uninstall: claude plugin uninstall strata-kit@strata-kit, then remove ~/.strata/runtime.
# POSIX sh only.

R=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
K="${STRATA_KIT:-$R}"
GIVEN_KIT="${STRATA_KIT:-}"; GIVEN_PY="${STRATA_PYTHON:-}"   # what the person set (the runner exports both later)
BASE="$HOME/.strata/runtime"
UV_URL="https://docs.astral.sh/uv/getting-started/installation/"
MODE="${1:-header}"

if [ ! -f "$K/tools/wizard.py" ] || [ ! -f "$K/kb/__main__.py" ]; then
  if [ "$MODE" = mcp ]; then echo "strata: no kit engine at $K (unset STRATA_KIT to use the plugin's own)" >&2; exit 1; fi
  echo "strata: no kit engine at $K — unset STRATA_KIT to use the plugin's own, or point it at a strata-kit clone"
  exit 0
fi

runtime_id() {
  id=$(cat "$K/pyproject.toml" "$K/uv.lock" 2>/dev/null | cksum | awk '{print $1}')
  printf '%s%s' "$id" "${STRATA_KB_EMBED:+-embed}"
}
ENV_DIR="$BASE/$(runtime_id)"

# P = the python, SRC = where it came from; status 1 when there is none yet
pick() {
  if [ -n "${STRATA_PYTHON:-}" ]; then P="$STRATA_PYTHON"; SRC="STRATA_PYTHON"; return 0; fi
  if [ -n "$GIVEN_KIT" ] && [ -x "$K/.venv/bin/python" ]; then P="$K/.venv/bin/python"; SRC="the clone's .venv"; return 0; fi
  if [ -f "$ENV_DIR/.strata-ready" ] && [ -x "$ENV_DIR/bin/python" ]; then P="$ENV_DIR/bin/python"; SRC="kit runtime"; return 0; fi
  return 1
}

# make $ENV_DIR with uv from the bundled lock. 0 made, 1 failed, 2 another run is making it
sync_env() {
  mkdir -p "$BASE" || return 1
  lock="$ENV_DIR.lock"
  if ! mkdir "$lock" 2>/dev/null; then
    pid=$(cat "$lock/pid" 2>/dev/null)
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then return 2; fi
    rm -rf "$lock"; mkdir "$lock" 2>/dev/null || return 2
  fi
  echo $$ > "$lock/pid"
  # --frozen: install exactly the lock, never rewrite it · --no-install-project: nothing is built from the plugin
  # folder, the engine runs from it in place · VIRTUAL_ENV unset so an activated venv of the person is not used
  ( unset VIRTUAL_ENV; UV_PROJECT_ENVIRONMENT="$ENV_DIR" exec uv sync --frozen --no-install-project --project "$K" \
      ${STRATA_KB_EMBED:+--extra embed} ) > "$ENV_DIR.log" 2>&1
  rc=$?
  [ $rc -eq 0 ] && [ -x "$ENV_DIR/bin/python" ] && : > "$ENV_DIR/.strata-ready" || rc=1
  rm -rf "$lock"
  return $rc
}

no_uv_line() {
  echo "strata: the kit needs Python 3.11+ and uv is not installed — install uv ($UV_URL) and open a new session; or set STRATA_PYTHON to a Python 3.11+ that has PyYAML, numpy and mcp"
}

# foreground: the python now, making the environment when needed (waits for a run already making it); exits 1 without
ensure() {
  pick && return 0
  command -v uv >/dev/null 2>&1 || { no_uv_line >&2; exit 1; }
  sync_env; rc=$?
  i=0
  while [ $rc -eq 2 ] && [ $i -lt 600 ] && ! pick; do sleep 1; i=$((i + 1)); done
  pick || { echo "strata: could not make the kit's Python environment — see $ENV_DIR.log" >&2; exit 1; }
}

export_session_env() {   # make the kit reachable from the agent's Bash commands (this session only, via Claude Code)
  [ -n "${CLAUDE_ENV_FILE:-}" ] || return 0
  [ -n "$GIVEN_KIT" ] || printf "export STRATA_KIT='%s'\n" "$K" >> "$CLAUDE_ENV_FILE"
  [ -n "$GIVEN_PY" ] || printf "export STRATA_PYTHON='%s'\n" "$P" >> "$CLAUDE_ENV_FILE"
}

case "$MODE" in
  header)
    if ! pick; then
      command -v uv >/dev/null 2>&1 || { no_uv_line; exit 0; }
      ( sh "$0" sync ) </dev/null >/dev/null 2>&1 &
      i=0; w="${STRATA_PREPARE_WAIT:-15}"
      while [ $i -lt "$w" ] && ! pick; do sleep 1; i=$((i + 1)); done
      if ! pick; then
        echo "strata: preparing the kit's Python environment (first run) in $ENV_DIR with uv — the header appears in the next session (log: $ENV_DIR.log)"
        exit 0
      fi
    fi
    export STRATA_KIT="$K"
    export_session_env
    out=$("$P" "$K/tools/wizard.py" header "$PWD" 2>&1) && printf '%s\n' "$out" \
      || printf 'strata: wizard header failed — the kit is NOT active in this session — %s (python: %s from %s — run: sh %s/hooks/run.sh sync, or set STRATA_PYTHON)\n' \
           "$(printf '%s' "$out" | tail -1)" "$P" "$SRC" "$R"
    exit 0 ;;
  pre-compact)
    pick || { echo "strata: pre-compact snapshot skipped — the kit's Python environment is not ready"; exit 0; }
    export STRATA_KIT="$K"
    "$P" "$K/kb" pre-compact || echo "strata: pre-compact snapshot failed (python: $P)"
    exit 0 ;;
  tool-hook)
    # Every shell command of the session comes through here: read the event, and start Python only when the command
    # looks like a test, a check or a build and the project is a strata project.
    IN=$(cat)
    case "$IN" in
      *test*|*check*|*build*|*lint*|*vet*|*clippy*|*tsc*|*depcruise*|*dependency-cruiser*|*verify*|*enforce*|*ruff*|*mypy*|*detekt*|*assemble*|*compile*|*xcodebuild*) ;;
      *) exit 0 ;;
    esac
    pick || exit 0
    export STRATA_KIT="$K"
    printf '%s' "$IN" | "$P" "$K/kb" records tool-hook --harness "${STRATA_HARNESS:-claude-code}" >/dev/null 2>&1
    exit 0 ;;
  mcp)
    ensure
    export STRATA_KIT="$K"
    PYTHONPATH="$K${PYTHONPATH:+:$PYTHONPATH}"; export PYTHONPATH
    exec "$P" -P -m kb.mcp ;;
  sync)
    pick && [ "$SRC" != "kit runtime" ] && { echo "strata: using $P ($SRC) — nothing to make"; exit 0; }
    command -v uv >/dev/null 2>&1 || { no_uv_line; exit 1; }
    sync_env; rc=$?
    [ $rc -eq 2 ] && { echo "strata: another run is making $ENV_DIR"; exit 0; }
    [ $rc -eq 0 ] && echo "strata: kit environment ready at $ENV_DIR" || echo "strata: uv sync failed — see $ENV_DIR.log"
    exit $rc ;;
  exec)
    shift
    ensure
    export STRATA_KIT="$K"
    exec "$P" "$@" ;;
  where)
    if pick; then echo "engine $K · python $P ($SRC)"; else echo "engine $K · python none yet (would be $ENV_DIR)"; fi
    exit 0 ;;
  *)
    echo "usage: sh $0 header|pre-compact|tool-hook|mcp|sync|where|exec ARGS…" >&2; exit 2 ;;
esac
