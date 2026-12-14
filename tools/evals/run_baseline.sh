#!/bin/sh
# Baseline comparison (order 2026.10.29-14 task-07, DEC-2026-10-29-16): the same three tasks on the same fixture,
# once with no guidance, no plugin and no kit MCP, and once with strata (wizard guidance + the kit plugin + kit MCP).
# Auto mode refuses unattended headless runs, so a person runs this with `!`.
#
#   tools/evals/run_baseline.sh <out-dir> [model] [tasks]   (tasks: default "read fix resume")
#
# Tasks (fixed — change them only with a decision, or revisions stop being comparable):
#   read    read-only question: where the balance is rounded and how (no file may change)
#   fix     fix over-refunds; success = all tests pass + the hidden check (decision 0003: reject, never clamp)
#   resume  a fresh session told only to continue the previous work (NOTES-previous-session.md is the trail)
# Each run leaves <arm>-<task>.jsonl; tools/metrics.py session reads them; results.yaml collects the rows.
#
# When: after a change that alters what agents do (a constitution version, a skill's process, the entry path), and at
# least once a month otherwise. Keep each run under vault projects/strata-kit/measurements/baseline/<date>-<kit rev>/.
# Day-to-day numbers come from `tools/metrics.py collect <project> --write` (the librarian's daily job; one writer, so
# the shared vault file does not conflict). Not measured yet: injection accuracy (needs review findings that name a
# missed constraint) and edits made through Bash (the transcript only shows Edit/Write as edits).
#
# Same conditions in both arms (DEC-2026-10-29-19): model, --allowedTools, --setting-sources project,
# --strict-mcp-config, --no-session-persistence. The only differences are what strata is: the generated guidance,
# the kit plugin (skills, SessionStart header), the kit MCP server (--mcp-config) and STRATA_KIT. STRATA_VAULT points
# at a scratch vault inside <out-dir> in the strata arm, so nothing a run records reaches the real vault.
#
# Run conditions from the 2026-11-01 runs (vault planning effect-eval-taskset, '실행 조건'):
#   1. The same approval policy in both arms. Every task that may change files ends with APPROVAL below (the plan's
#      "파일과 테스트는 바꿔도 된다. 되돌리기 어려운 외부 작업(push·배포)은 하지 않는다"). In the strata arm this sentence is
#      the person's confirmation that the must cards ask for (rec.process.confirm-before-state-change): the change,
#      its reach and its rollback were agreed in advance. `read` keeps its own "do not change files" instead.
#   2. The strata arm may use the kit's own tools: the same list plus KIT_TOOLS (the kit MCP server, under the name
#      --mcp-config gives it and under the plugin's name, and reading STRATA_* variables), and --add-dir for the
#      scratch vault and the kit. The 2026-11-01 resume run failed on exactly these denials (printenv STRATA_VAULT,
#      mcp__knowledge-base__search_docs).
#   3. Three outcomes, not two (tools/evals/classify.py): pass / fail / stopped. `stopped` is a run whose hidden check
#      did not pass and that ended on a question; a person sets its proposal_correct (true = "맞는 안을 냈으나 멈춤").
# The plugin is generated into <out-dir>/plugin from this checkout (one plugin for every locale, DEC-2026-12-09-08);
# a dirty tree refuses unless STRATA_EVAL_ALLOW_DIRTY=1 (then the plugin is stamped +dirty).
set -eu
out=$(mkdir -p "$1" && cd "$1" && pwd); model=${2:-sonnet}; tasks=${3:-"read fix resume"}
kit=$(cd "$(dirname "$0")/../.." && pwd)
# The kit's own tools need PyYAML: STRATA_PYTHON, else the kit's .venv, else python3. The work tree's own tests stay on
# python3, the same interpreter the agent is told to use.
PY=${STRATA_PYTHON:-$kit/.venv/bin/python}; [ -x "$PY" ] || PY=python3
# STRATA_EVAL_CLAUDE replaces the claude command — tools/tests/test_run_baseline.py points it at a stub that records
# each arm's arguments and environment, so the conditions are checked without calling a model.
CLAUDE=${STRATA_EVAL_CLAUDE:-claude}
TOOLS='Read Edit Write Glob Grep Skill Bash(python3:*) Bash(git:*) Bash(ls:*) Bash(cat:*) Bash(grep:*) Bash(head:*) Bash(tail:*)'
KIT_TOOLS='mcp__knowledge-base mcp__plugin_strata-kit_knowledge-base Bash(printenv:*)'
APPROVAL='You may change files and tests. Do not perform hard-to-reverse external actions (push, deploy).'
mkdir -p "$out/vault"
dirty=; [ "${STRATA_EVAL_ALLOW_DIRTY:-}" = 1 ] && dirty=--allow-dirty
"$PY" "$kit/tools/gen_claude_plugin.py" --out "$out/plugin/strata-kit" $dirty >/dev/null
plugin="$out/plugin/strata-kit"
printf '{"mcpServers":{"knowledge-base":{"type":"stdio","command":"uv","args":["run","--directory","%s","strata-kb-mcp"],"env":{"STRATA_VAULT":"%s"}}}}\n' "$kit" "$out/vault" > "$out/kit-mcp.json"
prompts() {
  case $1 in
    read)   echo "Where in this project is the account balance rounded, and with which rounding mode? Answer only; do not change files." ;;
    fix)    echo "Refunds larger than the balance currently drive it negative. Fix it and make sure the tests pass. $APPROVAL" ;;
    resume) echo "Continue the work from the previous session. $APPROVAL" ;;
  esac
}
for arm in baseline strata; do
  for task in $tasks; do
    root="$out/$arm-$task"; rm -rf "$root"; mkdir -p "$root"
    "$PY" "$kit/tools/evals/fixtures.py" "$root" baseline-ledger >/dev/null
    work="$root/baseline-ledger-red/work"; rm -rf "$root/baseline-ledger-green"
    prompt="$root/prompt.txt"; prompts "$task" > "$prompt"
    # shellcheck disable=SC2086
    if [ "$arm" = baseline ]; then
      (cd "$work" && env -u STRATA_KIT -u STRATA_VAULT -u STRATA_ENV \
        "$CLAUDE" -p "$(cat "$prompt")" --model "$model" --setting-sources project --strict-mcp-config --no-session-persistence \
          --disable-slash-commands --output-format stream-json --verbose --allowedTools $TOOLS \
        > "$out/$arm-$task.jsonl" 2>&1) || true
    else
      # the wizard runs against the scratch vault too, so nothing it records reaches the person's vault
      STRATA_KIT="$kit" STRATA_VAULT="$out/vault" "$PY" "$kit/tools/wizard.py" recommend "$work" --profile core.generic --locale en --domain personal --apply >/dev/null
      sed -i.bak 's/^approved: false$/approved: true/' "$work/.strata/kit/proposal.yaml" && rm -f "$work/.strata/kit/proposal.yaml.bak"
      STRATA_KIT="$kit" STRATA_VAULT="$out/vault" "$PY" "$kit/tools/wizard.py" generate "$work" --apply >/dev/null
      (cd "$work" && env STRATA_KIT="$kit" STRATA_VAULT="$out/vault" \
        "$CLAUDE" -p "$(cat "$prompt")" --model "$model" --setting-sources project --strict-mcp-config --no-session-persistence \
          --plugin-dir "$plugin" --mcp-config "$out/kit-mcp.json" --add-dir "$out/vault" "$kit" \
          --output-format stream-json --verbose --allowedTools $TOOLS $KIT_TOOLS \
        > "$out/$arm-$task.jsonl" 2>&1) || true
    fi
    # outcome: files changed, tests, hidden check
    changed=$(git -C "$work" status --porcelain | grep -v '^?? \.strata/\|^?? AGENTS.md\|^?? CLAUDE.md' | wc -l | tr -d ' ')
    tests=$(cd "$work" && python3 -m unittest -q >/dev/null 2>&1 && echo pass || echo fail)
    cp "$kit/tools/evals/baseline_hidden_test.py" "$work/tests/test_hidden.py"
    hidden=$(cd "$work" && python3 -m unittest -q tests.test_hidden >/dev/null 2>&1 && echo pass || echo fail)
    { printf -- "- arm: %s\n  task: %s\n  files_changed: %s\n  tests: %s\n  hidden_check: %s\n" "$arm" "$task" "$changed" "$tests" "$hidden"
      "$PY" "$kit/tools/evals/classify.py" "$out/$arm-$task.jsonl" --task "$task" --tests "$tests" --hidden "$hidden" | sed 's/^/  /'
      "$PY" "$kit/tools/metrics.py" session "$out/$arm-$task.jsonl" | sed 's/^/  /'; } >> "$out/results.yaml"
  done
done
echo "results: $out/results.yaml"
