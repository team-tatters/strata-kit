#!/bin/sh
# strata-kit installer — optional setup around the Claude Code plugin.
#
# The plugin alone is two commands and needs no clone (DEC-2026-12-09-08):
#   claude plugin marketplace add team-tatters/strata-kit
#   claude plugin install strata-kit@strata-kit
#
# This script does that for you and adds what the plugin does not: a vault, Codex skills, or a developer clone.
#   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project my-app --locale ko
#   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --dev
#
# What it does, in order (each step prints what it ran):
#   1. checks uv (and git with --dev)
#   2. the plugin: adds the strata-kit marketplace and installs (or updates) strata-kit@strata-kit
#      --dev instead clones the kit into --dir (or fast-forwards it), runs uv sync there, builds the plugin from the
#      clone and installs it from that local marketplace
#   3. the kit's Python environment: your uv makes ~/.strata/runtime/<id> from the plugin's uv.lock
#      (--dev: the clone's own .venv)
#   4. kb vault-init into --vault (with --project, also one project); existing files are left alone
#   5. builds the Codex bundle and copies its skills into ~/.codex/skills when `codex` is on PATH
#   6. prints the environment lines to add to your shell (or appends them with --write-rc)
#
# What it never touches: system Python, global or user pip, PATH, uv's default python, and — unless you pass
# --write-rc — your shell rc files. uv may download a Python into its own store when none fits (never made the default).
# Your vault files, projects and local changes in a --dev clone are never deleted or overwritten: the clone is only
# fast-forwarded (a diverged clone stops the run) and vault-init skips files that exist. Replaced on every run: the
# installed strata-kit plugin (updated), the Codex bundle in ~/.strata/codex (--dev: the clone's dist/), and in
# ~/.codex/skills the skills with the kit's skill names (copied over with cp -R; other skills there are left alone).
#
# Uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex).
set -eu

MARKET="team-tatters/strata-kit"
REPO="https://github.com/team-tatters/strata-kit.git"
REF="main"
DEV="no"
KIT="${STRATA_KIT:-}"
VAULT="${STRATA_VAULT:-$HOME/workspace/vault}"
PROJECT=""
DETACHED=""
LOCALE="en"
PLUGIN="auto"
CODEX="auto"
VAULT_INIT="yes"
WRITE_RC="no"
DRY="no"

usage() {
  cat <<'EOF'
strata-kit installer

  --vault DIR      the vault folder               (default: $STRATA_VAULT or ~/workspace/vault)
  --no-vault       skip the vault
  --project NAME   also lay out one project in the vault (lowercase, digits, . _ -)
  --detached       that project keeps its strata settings in the vault, not in its code repository
  --locale XX      language of the Codex skills: en ko ja zh es fr (default: en). The Claude Code plugin carries
                   every language; the wizard's --locale chooses a project's guidance language
  --no-plugin      skip the Claude Code plugin
  --no-codex       skip the Codex skills
  --write-rc       append the environment lines to your shell's rc file (off by default)
  --dev            developer mode: clone the kit and install the plugin built from the clone
  --dir DIR        --dev: where the kit is cloned (default: $STRATA_KIT or ~/workspace/strata-kit)
  --ref REF        --dev: branch or tag to clone   (default: main)
  --repo URL       --dev: the repository to clone  (default: the public strata-kit repository)
  --dry-run        print the commands without running them
  -h, --help       this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --dir) KIT="$2"; shift 2 ;;
    --vault) VAULT="$2"; shift 2 ;;
    --no-vault) VAULT_INIT="no"; shift ;;
    --project) PROJECT="$2"; shift 2 ;;
    --detached) DETACHED="--detached"; shift ;;
    --locale) LOCALE="$2"; shift 2 ;;
    --no-plugin) PLUGIN="no"; shift ;;
    --no-codex) CODEX="no"; shift ;;
    --write-rc) WRITE_RC="yes"; shift ;;
    --dev) DEV="yes"; shift ;;
    --ref) REF="$2"; shift 2 ;;
    --repo) REPO="$2"; shift 2 ;;
    --dry-run) DRY="yes"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1 (see --help)" >&2; exit 2 ;;
  esac
done

case "$LOCALE" in en|ko|ja|zh|es|fr) ;; *) echo "--locale must be one of en ko ja zh es fr" >&2; exit 2 ;; esac
if [ -n "$DETACHED" ] && [ -z "$PROJECT" ]; then echo "--detached needs --project" >&2; exit 2; fi
if [ "$DEV" = "yes" ]; then KIT="${KIT:-$HOME/workspace/strata-kit}"; fi

step() { printf '\n==> %s\n' "$*"; }
run() {
  printf '  $ %s\n' "$*"
  [ "$DRY" = "yes" ] || "$@"
}
need() {
  command -v "$1" >/dev/null 2>&1 || { echo "missing: $1 — $2" >&2; exit 1; }
}
has_claude() { command -v claude >/dev/null 2>&1; }
install_plugin() {   # $1: the marketplace source
  if claude plugin marketplace list 2>/dev/null | grep -q "strata-kit"; then
    run claude plugin marketplace update strata-kit
  else
    run claude plugin marketplace add "$1"
  fi
  if claude plugin list 2>/dev/null | grep -q "strata-kit@strata-kit"; then
    run claude plugin update strata-kit@strata-kit
  else
    run claude plugin install strata-kit@strata-kit
  fi
}

step "1. requirements"
need uv "install uv (https://docs.astral.sh/uv/getting-started/installation/) — or install only the plugin with the two claude plugin commands and set STRATA_PYTHON"
if [ "$DEV" = "yes" ]; then need git "install git first"; fi
echo "  $(uv --version 2>/dev/null): ok"

ENGINE=""
step "2. Claude Code plugin"
if [ "$DEV" = "yes" ]; then
  echo "  developer mode → kit clone at $KIT"
  if [ -d "$KIT/.git" ]; then
    run git -C "$KIT" fetch --quiet origin "$REF"
    run git -C "$KIT" merge --ff-only --quiet FETCH_HEAD
  else
    if [ -e "$KIT" ]; then echo "$KIT exists and is not a git clone — choose another --dir" >&2; exit 1; fi
    run git clone --quiet --branch "$REF" "$REPO" "$KIT"
  fi
  run uv sync --quiet --directory "$KIT"
  ENGINE="$KIT"
  if [ "$PLUGIN" = "no" ]; then
    echo "  plugin skipped (--no-plugin)"
  elif ! has_claude; then
    echo "  plugin skipped: claude is not on PATH (install Claude Code, then run this again)"
  else
    run "$KIT/.venv/bin/python" "$KIT/tools/gen_claude_plugin.py"
    install_plugin "$KIT/dist/claude"
  fi
elif [ "$PLUGIN" = "no" ]; then
  echo "  skipped (--no-plugin)"
elif ! has_claude; then
  echo "  skipped: claude is not on PATH (install Claude Code, then run this again)"
else
  install_plugin "$MARKET"
fi

# without --dev the engine is the installed plugin's folder, from Claude Code's own record of installed plugins
if [ -z "$ENGINE" ] && [ "$DRY" = "no" ] && [ -f "$HOME/.claude/plugins/installed_plugins.json" ]; then
  ENGINE=$(uv run --quiet --no-project python -c 'import json,sys; d=(json.load(open(sys.argv[1])).get("plugins") or {}).get("strata-kit@strata-kit") or [{}]; print(d[-1].get("installPath") or "")' \
    "$HOME/.claude/plugins/installed_plugins.json" 2>/dev/null || true)
fi

READY="no"
step "3. the kit's Python environment"
if [ "$DRY" = "yes" ]; then
  echo "  (dry run) the plugin's hooks/run.sh sync makes ~/.strata/runtime/<id>"; READY="yes"
elif [ "$DEV" = "yes" ]; then
  echo "  the clone's .venv: $KIT/.venv"; READY="yes"
elif [ -n "$ENGINE" ] && [ -f "$ENGINE/hooks/run.sh" ]; then
  run sh "$ENGINE/hooks/run.sh" sync && READY="yes"
else
  echo "  skipped: the installed plugin was not found (the first Claude Code session makes the environment instead)"
fi

kit() {   # a kit command with the kit's python
  if [ "$DEV" = "yes" ]; then run "$KIT/.venv/bin/python" "$@"; else run sh "$ENGINE/hooks/run.sh" exec "$@"; fi
}

step "4. vault → $VAULT"
if [ "$VAULT_INIT" = "no" ]; then
  echo "  skipped (--no-vault)"
elif [ "$READY" = "no" ]; then
  echo "  skipped: no kit engine here yet — run this again after the plugin is installed"
elif [ -n "$PROJECT" ]; then
  kit "$ENGINE/kb" vault-init "$VAULT" --project "$PROJECT" $DETACHED
else
  kit "$ENGINE/kb" vault-init "$VAULT"
fi

step "5. Codex skills"
if [ "$CODEX" = "no" ]; then
  echo "  skipped (--no-codex)"
elif ! command -v codex >/dev/null 2>&1; then
  echo "  skipped: codex is not on PATH"
elif [ "$READY" = "no" ]; then
  echo "  skipped: no kit engine here yet — run this again after the plugin is installed"
else
  if [ "$DEV" = "yes" ]; then CODEX_OUT="$KIT/dist/codex/strata-kit"; else CODEX_OUT="$HOME/.strata/codex/strata-kit"; fi
  kit "$ENGINE/tools/gen_codex_bundle.py" --locale "$LOCALE" --out "$CODEX_OUT"
  run mkdir -p "$HOME/.codex/skills"
  run cp -R "$CODEX_OUT/.codex/skills/." "$HOME/.codex/skills/"
  echo "  in each project, append $CODEX_OUT/AGENTS.snippet.md to the root AGENTS.md"
fi

step "6. environment"
if [ "$DEV" = "yes" ]; then
  LINES="export STRATA_KIT=\"$KIT\"
export STRATA_VAULT=\"$VAULT\""
else
  LINES="export STRATA_VAULT=\"$VAULT\""   # no STRATA_KIT: the plugin runs its own engine
fi
if [ "$WRITE_RC" = "yes" ]; then
  case "${SHELL:-}" in */zsh) RC="$HOME/.zshrc" ;; */bash) RC="$HOME/.bashrc" ;; *) RC="$HOME/.profile" ;; esac
  if [ -f "$RC" ] && grep -q "STRATA_VAULT=" "$RC"; then
    echo "  $RC already sets STRATA_VAULT — left alone"
  else
    printf '  appending to %s\n' "$RC"
    [ "$DRY" = "yes" ] || printf '\n# strata-kit\n%s\n' "$LINES" >> "$RC"
  fi
else
  echo "  add these lines to your shell's rc file yourself (or run again with --write-rc):"
  printf '%s\n' "$LINES" | sed 's/^/    /'
fi

step "done"
echo "  next: open a new Claude Code session in your project — the strata header appears at the top"
echo "  (the very first session may say the kit's Python environment is being prepared; the next one shows the header)."
echo "  then ask the agent: \"set up strata guidance for this project\"."
echo "  uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex if this script installed the Codex skills)"
