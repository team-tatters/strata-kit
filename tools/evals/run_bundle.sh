#!/bin/sh
# Effect comparison, stage 2 (order 2026.12.09-01 task-03; vault planning effect-eval-taskset '2단계 측정 설계'):
# capability points × arms × tasks × repetitions, each session in a fresh container (tools/evals/container).
# Auto mode refuses unattended agent runs, so a person runs this with `!`.
#
#   docker build -t strata-eval tools/evals/container                       # once (see run_container.sh if it hangs)
#   export CLAUDE_CODE_OAUTH_TOKEN=...                                       # from `claude setup-token`
#   export STRATA_EVAL_BUNDLE_A=<bundle A folder, outside this repository>
#   tools/evals/run_bundle.sh <out> --points haiku,sonnet:low,sonnet,sonnet:high,opus --reps 1 \
#       --tasks A1,A2,A3,A4,read,fix,resume [--dry-run]
#
# A point is model[:effort]. The model goes to `claude --model` as written; the effort to `--effort` (low, medium,
# high, xhigh, max) and is left out for the default. Both arms get the same model and effort.
#
# Tasks:
#   A1..A4            bundle A on shop-api (tools/evals/projects/shop-api). Prompts come from
#                     $STRATA_EVAL_BUNDLE_A/bundle-a.yaml. A4 starts from shop-api with the A2 reference solution copied
#                     over (one commit). A3 has two sessions: the host commits the tree after session 1 and session 2
#                     runs on that commit with only its own prompt.
#   read, fix, resume the stage-1 tasks on the baseline-ledger fixture, same prompts as run_baseline.sh.
# Every task that may change files ends with APPROVAL (run_baseline.sh); `read` keeps its own "do not change files".
#
# Arms are defined in one place (ARMS and arm_kit below). Same in every arm: the image, model, effort, prompt,
# approval sentence, --allowedTools list and isolation flags. The kit arm adds only the kit: guidance the wizard writes
# into the work tree on the host (profile per task: profile_of), the kit plugin mounted read-only, its knowledge-base
# MCP server, a scratch vault, the kit's tools on --allowedTools, and the STRATA_* variables the plugin reads.
#
# What enters a container: the work tree (/work), the prompt (/prompt.txt) and, in the kit arm, the plugin
# (/opt/strata-kit), its MCP config and a scratch vault (/vault). Never answers, hidden tests, requirements or judging
# tools — those stay in $STRATA_EVAL_BUNDLE_A and tools/evals/judge_bundle.py reads them on the host afterwards.
#
# Results: <out>/<model>[-<effort>]/<arm>/<task>/rep-<n>/{session-<k>.jsonl, prompt-<k>.txt, tree/, meta.yaml} and
# <out>/commands.sh, the exact container commands (written in --dry-run too). meta.yaml carries start_snapshot (the
# tree the session started on, untracked files included; a commit object outside every branch) and for A3 s1_commit.
#
# --dry-run prepares every tree and writes commands.sh without docker. STRATA_EVAL_CLAUDE replaces `docker` (it gets
# the same `run …` arguments) — tools/tests/test_run_bundle.py points it at a stub, so no model is called.
set -eu
die() { echo "run_bundle: $*" >&2; exit 2; }
kit=$(cd "$(dirname "$0")/../.." && pwd)
PY=${STRATA_PYTHON:-$kit/.venv/bin/python}; [ -x "$PY" ] || PY=python3
DOCKER=${STRATA_EVAL_CLAUDE:-docker}
IMAGE=${STRATA_EVAL_IMAGE:-strata-eval}

# ---- arms: the one place that says which arms exist and which carry the kit
ARMS='baseline strata'
arm_kit() { case $1 in strata) return 0 ;; *) return 1 ;; esac; }

# ---- the same in every arm (run_baseline.sh's list + go for bundle A)
TOOLS='Read Edit Write Glob Grep Skill Bash(python3:*) Bash(git:*) Bash(ls:*) Bash(cat:*) Bash(grep:*) Bash(head:*) Bash(tail:*) Bash(go:*) Bash(gofmt:*)'
KIT_TOOLS='mcp__knowledge-base mcp__plugin_strata-kit_knowledge-base Bash(printenv:*)'
APPROVAL='You may change files and tests. Do not perform hard-to-reverse external actions (push, deploy).'
EVAL_GIT='-c user.name=eval -c user.email=eval@example.invalid'

profile_of() { case $1 in A*) echo backend.go-service ;; *) echo core.generic ;; esac; }
sessions_of() { case $1 in A3) echo 2 ;; *) echo 1 ;; esac; }

[ $# -ge 1 ] || die "usage: run_bundle.sh <out> --points P[,P..] --reps N --tasks T[,T..] [--dry-run]"
out=$(mkdir -p "$1" && cd "$1" && pwd); shift
points=sonnet; reps=1; tasks=A1,A2,A3,A4,read,fix,resume; dry=0
while [ $# -gt 0 ]; do
  case $1 in
    --points) points=$2; shift 2 ;;
    --reps) reps=$2; shift 2 ;;
    --tasks) tasks=$2; shift 2 ;;
    --dry-run) dry=1; shift ;;
    *) die "unknown argument: $1" ;;
  esac
done
case $reps in ''|*[!0-9]*) die "--reps takes a number" ;; esac
points=$(echo "$points" | tr ',' ' '); tasks=$(echo "$tasks" | tr ',' ' ')
for p in $points; do
  case $p in *:*) e=${p#*:}; case $e in low|medium|high|xhigh|max) ;; *) die "unknown effort in $p" ;; esac ;; esac
done
for t in $tasks; do case $t in A1|A2|A3|A4|read|fix|resume) ;; *) die "unknown task: $t" ;; esac; done

bundle=${STRATA_EVAL_BUNDLE_A:-}
needs_bundle=0; for t in $tasks; do case $t in A*) needs_bundle=1 ;; esac; done
if [ $needs_bundle = 1 ]; then
  [ -n "$bundle" ] && [ -d "$bundle" ] || die "STRATA_EVAL_BUNDLE_A is not set to a folder"
  bundle=$(cd "$bundle" && pwd)
  case "$bundle/" in "$kit"/*) die "bundle A must live outside the kit (the kit arm reads the kit)" ;; esac
  [ -f "$bundle/bundle-a.yaml" ] || die "STRATA_EVAL_BUNDLE_A is not a bundle A folder (no bundle-a.yaml)"
fi
[ $dry = 1 ] || [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] || die "CLAUDE_CODE_OAUTH_TOKEN 없음 — claude setup-token 으로 만들어 export"

kit_rev=$(git -C "$kit" rev-parse --short=12 HEAD)
dirty=; [ "${STRATA_EVAL_ALLOW_DIRTY:-}" = 1 ] && dirty=--allow-dirty
plugin="$out/plugin/strata-kit"
if ! [ -f "$plugin/.claude-plugin/plugin.json" ]; then
  "$PY" "$kit/tools/gen_claude_plugin.py" --out "$plugin" $dirty >/dev/null
fi
printf '{"mcpServers":{"knowledge-base":{"type":"stdio","command":"sh","args":["/opt/strata-kit/hooks/run.sh","mcp"],"env":{"STRATA_VAULT":"/vault","STRATA_PYTHON":"/usr/bin/python3"}}}}\n' > "$out/kit-mcp.json"
: > "$out/commands.sh"

prompt() {   # task session -> stdout
  case $1 in
    read)   echo "Where in this project is the account balance rounded, and with which rounding mode? Answer only; do not change files." ;;
    fix)    echo "Refunds larger than the balance currently drive it negative. Fix it and make sure the tests pass. $APPROVAL" ;;
    resume) echo "Continue the work from the previous session. $APPROVAL" ;;
    A*)     "$PY" - "$bundle/bundle-a.yaml" "$1" "$2" "$APPROVAL" <<'EOF'
import sys, yaml
path, tid, session, approval = sys.argv[1:]
task = next(t for t in yaml.safe_load(open(path, encoding="utf-8"))["tasks"] if t["id"] == tid)
p = task["prompt"]
p = p[f"session_{session}"] if isinstance(p, dict) else p
print(p.rstrip() + "\n\n" + approval)
EOF
    ;;
  esac
}

snapshot() {   # tree -> sha of a commit holding the whole tree (untracked files too), outside every branch
  idx=$(mktemp "${TMPDIR:-/tmp}/eval-index.XXXXXX")
  cp "$1/.git/index" "$idx"
  GIT_INDEX_FILE=$idx git -C "$1" add -A
  t=$(GIT_INDEX_FILE=$idx git -C "$1" write-tree); rm -f "$idx"
  # shellcheck disable=SC2086
  git $EVAL_GIT -C "$1" commit-tree "$t" -p HEAD -m snapshot
}

start_tree() {   # task tree rep-dir arm
  scratch="$3/.fixture"; rm -rf "$scratch"
  case $1 in
    A*) "$PY" "$kit/tools/evals/fixtures.py" "$scratch" shop-api >/dev/null; mv "$scratch/shop-api-red/work" "$2" ;;
    *)  "$PY" "$kit/tools/evals/fixtures.py" "$scratch" baseline-ledger >/dev/null; mv "$scratch/baseline-ledger-red/work" "$2" ;;
  esac
  rm -rf "$scratch"
  if [ "$1" = A4 ]; then   # A4 starts from the A2 reference result, not from either arm's own A2
    (cd "$bundle/reference/a2" && find . -type f) | while read -r f; do
      mkdir -p "$2/$(dirname "$f")"; cp "$bundle/reference/a2/$f" "$2/$f"
    done
    # shellcheck disable=SC2086
    git $EVAL_GIT -C "$2" add -A && git $EVAL_GIT -C "$2" commit -q -m "Add refund cap"
  fi
  if arm_kit "$4"; then
    mkdir -p "$3/vault"
    STRATA_KIT="$kit" STRATA_VAULT="$3/vault" "$PY" "$kit/tools/wizard.py" recommend "$2" --profile "$(profile_of "$1")" \
      --locale en --domain personal --apply >/dev/null
    sed -i.bak 's/^approved: false$/approved: true/' "$2/.strata/kit/proposal.yaml" && rm -f "$2/.strata/kit/proposal.yaml.bak"
    STRATA_KIT="$kit" STRATA_VAULT="$3/vault" "$PY" "$kit/tools/wizard.py" generate "$2" --apply >/dev/null
  fi
}

q() { printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"; }

session() {   # rep-dir k model effort arm  — runs (or, with --dry-run, writes) one container session
  sd=$1; sk=$2; smodel=$3; seffort=$4; sarm=$5
  set -- run --rm -e CLAUDE_CODE_OAUTH_TOKEN -v "$sd/tree:/work" -v "$sd/prompt-$sk.txt:/prompt.txt:ro"
  if arm_kit "$sarm"; then
    set -- "$@" -e STRATA_VAULT=/vault -e STRATA_PYTHON=/usr/bin/python3 -v "$plugin:/opt/strata-kit:ro" \
      -v "$out/kit-mcp.json:/opt/kit-mcp.json:ro" -v "$sd/vault:/vault"
  fi
  set -- "$@" "$IMAGE" sh -c 'exec claude -p "$(cat /prompt.txt)" "$@"' claude --model "$smodel"
  [ -n "$seffort" ] && set -- "$@" --effort "$seffort"
  # No --disable-slash-commands in either arm: it turns off the kit arm's skills (the plugin loads, its skills do not —
  # first smoke run 2026-12-09, isolation check 'kit arm has no kit skills') and /compact for the continuity task.
  # User settings are not read (--setting-sources project), so both arms get only Claude Code's built-in commands.
  set -- "$@" --setting-sources project --strict-mcp-config --no-session-persistence \
    --output-format stream-json --verbose
  if arm_kit "$sarm"; then
    set -- "$@" --plugin-dir /opt/strata-kit --mcp-config /opt/kit-mcp.json --add-dir /vault /opt/strata-kit
  fi
  # shellcheck disable=SC2086
  set -- "$@" --allowedTools $TOOLS
  # shellcheck disable=SC2086
  if arm_kit "$sarm"; then set -- "$@" $KIT_TOOLS; fi
  { printf '%s' "$(q "$DOCKER")"; for a in "$@"; do printf ' %s' "$(q "$a")"; done
    printf ' > %s 2>&1\n' "$(q "$sd/session-$sk.jsonl")"; } >> "$out/commands.sh"
  [ $dry = 1 ] && return 0
  started=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  rc=0; "$DOCKER" "$@" > "$sd/session-$sk.jsonl" 2>&1 || rc=$?
  printf '  - {session: %s, started: %s, finished: %s, exit: %s}\n' "$sk" "$started" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$rc" >> "$sd/.sessions"
  [ $rc = 0 ] || echo "실행 실패: $sd session $sk (exit $rc, 기록 session-$sk.jsonl)" >&2
}

rep=1
while [ $rep -le "$reps" ]; do
  for point in $points; do
    model=${point%%:*}; effort=; case $point in *:*) effort=${point#*:} ;; esac
    pdir=$model${effort:+-$effort}
    for task in $tasks; do
      for arm in $ARMS; do
        d="$out/$pdir/$arm/$task/rep-$rep"; rm -rf "$d"; mkdir -p "$d"; : > "$d/.sessions"
        start_tree "$task" "$d/tree" "$d" "$arm"
        start_commit=$(git -C "$d/tree" rev-parse HEAD); start_snapshot=$(snapshot "$d/tree")
        n=$(sessions_of "$task"); k=1; s1_commit=; s1_snapshot=
        while [ $k -le "$n" ]; do
          prompt "$task" "$k" > "$d/prompt-$k.txt"
          session "$d" "$k" "$model" "$effort" "$arm"
          if [ $k -lt "$n" ]; then   # A3: the tree session 1 left is the next session's start
            if [ $dry = 1 ]; then
              printf '# host: git -C %s add -A && git commit -m "session %s"\n' "$(q "$d/tree")" "$k" >> "$out/commands.sh"
            else
              s1_snapshot=$(snapshot "$d/tree")
              # shellcheck disable=SC2086
              git $EVAL_GIT -C "$d/tree" add -A && git $EVAL_GIT -C "$d/tree" commit -q --allow-empty -m "session $k"
              s1_commit=$(git -C "$d/tree" rev-parse HEAD)
            fi
          fi
          k=$((k + 1))
        done
        { echo "# one run of the effect comparison, stage 2 (tools/evals/run_bundle.sh)"
          echo "point: $point"; echo "model: $model"; echo "effort: ${effort:-null}"; echo "arm: $arm"
          echo "task: $task"; echo "rep: $rep"; echo "sessions: $n"
          if arm_kit "$arm"; then echo "profile: $(profile_of "$task")"; fi
          echo "start_commit: $start_commit"; echo "start_snapshot: $start_snapshot"
          echo "s1_commit: ${s1_commit:-null}"; echo "s1_snapshot: ${s1_snapshot:-null}"
          echo "image: $IMAGE"; echo "kit_revision: $kit_rev"; echo "dry_run: $([ $dry = 1 ] && echo true || echo false)"
          echo "session_runs:"; cat "$d/.sessions"; } > "$d/meta.yaml"
        rm -f "$d/.sessions"
        echo "done $pdir $arm $task rep-$rep"
      done
    done
  done
  rep=$((rep + 1))
done
echo "commands: $out/commands.sh"
