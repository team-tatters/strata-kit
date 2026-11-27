#!/bin/sh
# strata-kit installer — one command for what the README's quick start does by hand.
#
#   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project my-app --locale ko
#
# What it does, in order (each step prints what it ran; nothing is deleted or overwritten):
#   1. checks git, python3 (3.11+) and uv
#   2. clones the kit into --dir, or fast-forwards it when it is already there
#   3. uv sync (the kit's Python environment)
#   4. kb vault-init into --vault (with --project, also one project); existing files are left alone
#   5. builds the Claude Code plugin and installs it (or updates it) when `claude` is on PATH
#   6. builds the Codex bundle and copies its skills into ~/.codex/skills when `codex` is on PATH
#   7. prints the two environment variables to add to your shell (or appends them with --write-rc)
#
# Run it again to update: the clone is fast-forwarded, the plugin and the Codex skills are rebuilt.
set -eu

REPO="https://github.com/team-tatters/strata-kit.git"
REF="main"
KIT="${STRATA_KIT:-$HOME/workspace/strata-kit}"
VAULT="${STRATA_VAULT:-$HOME/workspace/vault}"
PROJECT=""
DETACHED=""
LOCALE="en"
PLUGIN="auto"
CODEX="auto"
WRITE_RC="no"
DRY="no"

usage() {
  cat <<'EOF'
strata-kit installer

  --dir DIR        where the kit is cloned        (default: $STRATA_KIT or ~/workspace/strata-kit)
  --vault DIR      the vault folder               (default: $STRATA_VAULT or ~/workspace/vault)
  --project NAME   also lay out one project in the vault (lowercase, digits, . _ -)
  --detached       that project keeps its strata settings in the vault, not in its code repository
  --locale XX      language of skills and guidance: en ko ja zh es fr   (default: en)
  --no-plugin      skip the Claude Code plugin
  --no-codex       skip the Codex skills
  --write-rc       append STRATA_KIT and STRATA_VAULT to your shell's rc file
  --ref REF        branch or tag to install       (default: main)
  --repo URL       the repository to clone        (default: the public strata-kit repository)
  --dry-run        print the commands without running them
  -h, --help       this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --dir) KIT="$2"; shift 2 ;;
    --vault) VAULT="$2"; shift 2 ;;
    --project) PROJECT="$2"; shift 2 ;;
    --detached) DETACHED="--detached"; shift ;;
    --locale) LOCALE="$2"; shift 2 ;;
    --no-plugin) PLUGIN="no"; shift ;;
    --no-codex) CODEX="no"; shift ;;
    --write-rc) WRITE_RC="yes"; shift ;;
    --ref) REF="$2"; shift 2 ;;
    --repo) REPO="$2"; shift 2 ;;
    --dry-run) DRY="yes"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1 (see --help)" >&2; exit 2 ;;
  esac
done

case "$LOCALE" in en|ko|ja|zh|es|fr) ;; *) echo "--locale must be one of en ko ja zh es fr" >&2; exit 2 ;; esac
if [ -n "$DETACHED" ] && [ -z "$PROJECT" ]; then echo "--detached needs --project" >&2; exit 2; fi

step() { printf '\n==> %s\n' "$*"; }
run() {
  printf '  $ %s\n' "$*"
  [ "$DRY" = "yes" ] || "$@"
}
need() {
  command -v "$1" >/dev/null 2>&1 || { echo "missing: $1 — $2" >&2; exit 1; }
}

step "1. requirements"
need git "install git first"
need python3 "install Python 3.11 or newer"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' \
  || { echo "python3 is $(python3 -V 2>&1); strata-kit needs 3.11 or newer" >&2; exit 1; }
need uv "install uv: https://docs.astral.sh/uv/getting-started/installation/"
echo "  git, python3 $(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])'), uv: ok"

step "2. kit → $KIT"
if [ -d "$KIT/.git" ]; then
  run git -C "$KIT" fetch --quiet origin "$REF"
  run git -C "$KIT" merge --ff-only --quiet FETCH_HEAD
else
  [ -e "$KIT" ] && { echo "$KIT exists and is not a git clone — choose another --dir" >&2; exit 1; }
  run git clone --quiet --branch "$REF" "$REPO" "$KIT"
fi

step "3. Python environment (uv sync)"
run uv sync --quiet --directory "$KIT"
PY="$KIT/.venv/bin/python"
[ "$DRY" = "yes" ] || [ -x "$PY" ] || PY=python3

step "4. vault → $VAULT"
if [ -n "$PROJECT" ]; then
  run "$PY" "$KIT/kb" vault-init "$VAULT" --project "$PROJECT" $DETACHED
else
  run "$PY" "$KIT/kb" vault-init "$VAULT"
fi

step "5. Claude Code plugin"
if [ "$PLUGIN" = "no" ]; then
  echo "  skipped (--no-plugin)"
elif ! command -v claude >/dev/null 2>&1; then
  echo "  skipped: claude is not on PATH (install Claude Code, then run this again)"
else
  run "$PY" "$KIT/tools/gen_claude_plugin.py" --locale "$LOCALE"
  if claude plugin marketplace list 2>/dev/null | grep -q "strata-kit"; then
    run claude plugin marketplace update strata-kit
  else
    run claude plugin marketplace add "$KIT/dist/claude"
  fi
  if claude plugin list 2>/dev/null | grep -q "strata-kit@strata-kit"; then
    run claude plugin update strata-kit@strata-kit
  else
    run claude plugin install strata-kit@strata-kit
  fi
fi

step "6. Codex skills"
if [ "$CODEX" = "no" ]; then
  echo "  skipped (--no-codex)"
elif ! command -v codex >/dev/null 2>&1; then
  echo "  skipped: codex is not on PATH"
else
  run "$PY" "$KIT/tools/gen_codex_bundle.py" --locale "$LOCALE"
  run mkdir -p "$HOME/.codex/skills"
  run cp -R "$KIT/dist/codex/strata-kit/.codex/skills/." "$HOME/.codex/skills/"
  echo "  in each project, append $KIT/dist/codex/strata-kit/AGENTS.snippet.md to the root AGENTS.md"
fi

step "7. environment"
LINES="export STRATA_KIT=\"$KIT\"
export STRATA_VAULT=\"$VAULT\""
if [ "$WRITE_RC" = "yes" ]; then
  case "${SHELL:-}" in */zsh) RC="$HOME/.zshrc" ;; */bash) RC="$HOME/.bashrc" ;; *) RC="$HOME/.profile" ;; esac
  if [ -f "$RC" ] && grep -q "STRATA_VAULT=" "$RC"; then
    echo "  $RC already sets STRATA_VAULT — left alone"
  else
    printf '  appending to %s\n' "$RC"
    [ "$DRY" = "yes" ] || printf '\n# strata-kit\n%s\n' "$LINES" >> "$RC"
  fi
else
  echo "  add these two lines to your shell's rc file (or run again with --write-rc):"
  printf '%s\n' "$LINES" | sed 's/^/    /'
fi

step "done"
echo "  next: open your project and run"
echo "    python3 \"$KIT/tools/wizard.py\" diagnose <project>"
echo "  or ask the agent: \"set up strata guidance for this project\"."
echo "  check the install any time with: python3 \"$KIT/tools/doctor.py\" <project>"
