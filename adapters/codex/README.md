# Codex adapter contract

Codex is the second target harness. It reads a root `AGENTS.md`, invokes skills by name (`$skill`), and accepts developer instructions per thread when driven through Quilt's app-server transport. Its hooks are a reviewed subset, so deterministic checks run in CI, git hooks and the Quilt gate rather than in the harness.

| Kit source | Codex surface | Generator (pending) |
|---|---|---|
| wizard output `AGENTS.md` | root `AGENTS.md` (the universal cross-tool file) | `tools/wizard.py generate` already writes it |
| `skills/*/SKILL.md` (+ `i18n/<locale>.md`) | `.codex/skills/<name>/SKILL.md`, invoked as `$<name>` | `tools/gen_codex_bundle.py` |
| `core/roles/agent-roles.yaml` | developer instructions per role (thread/start), delivered by Quilt | Quilt reads the roles file (see `adapters/quilt/README.md`) |
| must cards | `AGENTS.md` section; also the gate policy when under Quilt | wizard |
| the session header and the pre-compaction snapshot | `hooks.json` → `SessionStart`, `PreCompact` → `sh "$STRATA_KIT/tools/plugin_run.sh" header\|pre-compact` | `tools/gen_codex_bundle.py` |
| layer and naming checkers | CI jobs and git pre-commit (not Codex hooks) | profile enforcement templates |

Every generated file carries `core_revision`; a Codex session that starts with `using-strata` prints the header and the revision so a stale bundle is visible.


## Hooks

Codex runs a command hook in the session's folder and adds its plain text to the model's context, so the header needs no wrapper. `hooks.json` goes to `$CODEX_HOME/hooks.json` (or a trusted project's `.codex/hooks.json`); `STRATA_KIT` must be set for the hook's shell. A hook runs only after it is trusted (`/hooks`); a non-interactive run passes `--dangerously-bypass-hook-trust`. Measured 2026-12-11 (codex 0.174, `codex exec`): the hook ran in the workspace and printed the twelve header lines before the first model request.

The header names its harness (`STRATA_HARNESS=codex`), so every header printed for a project leaves one line in that project's `.strata/local/delivery.yaml`; a session whose project has no line was never given the header. `hooks.json` also registers `PostToolUse` → `tool-hook`: after a shell command that ran tests, a check or a build, the outcome is appended to the project's `.strata/local/verify/<session>.yaml` with no part for the model. Codex sends a passing and a failing command as the same event, with the output and no exit code (read with a logging hook, codex 0.174, 2026-12-12), so the outcome is read from the output and is `unknown` where the output shows neither a pass nor a failure. Checked in a real session on 2026-12-12: a passing test, a failing test and `ls` left two entries, passed and failed (DEC-2026-12-12-02).
