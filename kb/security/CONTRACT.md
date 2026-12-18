# Security core — the contract the Quilt hub calls

The Quilt hub's runner calls only the five commands below, after a person has said yes in the app. The judgement and
the record stay in the core: the hub passes arguments, reads the one-line result and the exit code, and reads the files
listed at the end. It never writes those files and never commits the vault — no command here commits either.

Source: strata-kit order 2026.12.18-01 (quilt DEC-2026-12-18-01). Kept true by `kb/tests/test_security_repo.py`
(`Contract`), which reads the status table, the exit codes, the history keys and the file locations back from this
document and compares them with the code.

## Commands

Every command is `python3 -m kb security <command>` run from the kit, with `STRATA_VAULT` set. Pass `--json` and read
exactly one line of JSON from stdout.

```
repo add     --project P [--env repo] --checkout PATH [--ref origin/main] --json
repo remove  --project P [--env repo] --reason TEXT --json
repo list    [--project P] --json
repo remake  --project P [--env repo] --json
repo export  --project P --env E --format cyclonedx|spdx [--out FILE] --json
```

- `repo add` registers one target `{project, environment, kind: sbom, checkout, ref}` at the end of the registry's
  targets. `--checkout` must be the top folder of a git checkout on this machine; a remote address is refused. The
  checkout must sit under the vault's parent folder and is written as `{workspace}/…`; one outside it is refused
  (`2`), so the registry never holds an absolute path. The same project/env, retired or not, is refused.
- `repo remove` deletes nothing. It adds `retired: "<YYYY-MM-DD>"` and `retired_reason` to the target. A retired
  target is no longer refreshed by `daily`, `inventory` or `sbom make`; its SBOM, list and history files stay. There
  is no command that takes a target out of the registry.
- `repo list` reads only.
- `repo remake` is `sbom make --force` for one registered target: it makes the SBOM again from the target's ref,
  without fetching. It starts git and docker and can run for many minutes. A retired or unknown target is refused
  before anything runs.
- `repo export` reads only. It exports the SBOM when there is one for the project/env, otherwise the inventory list.
  A retired target is still exported. Without `--out` and with `--json`, the document rides in the result line under
  `document`.

`sbom make` and `inventory` have no `--json` and are not part of this contract; the hub uses `repo remake` instead of
`sbom make`. `daily` belongs to the librarian's scheduled job.

## Result line

Every result line carries `command`, `code`, `status` and `reason` (empty when done). When a repo command is not done,
those four are all there is. When it is done:

| command | extra keys |
|---|---|
| repo add | `project`, `environment`, `target` (`project`, `environment`, `kind`, `checkout`, `ref`), `registry` |
| repo remove | `project`, `environment`, `retired`, `retired_reason`, `registry` |
| repo list | `targets`: each `project`, `environment`, `kind`, `checkout`, `ref`, `sources`, `retired`, `retired_reason` (absent ones are null) |
| repo remake | `project`, `environment`, `made_at`, `commit`, `committed_at`, `image`, `network`, `components`, `sha256`, `sbom` (path of the made file) |
| repo export | always `project`, `environment`, `format`, `source` (`sbom` or `inventory`), `source_paths`, `components`, `out`; `document` when there is no `--out` |

The `command` value is `repo add`, `repo remove`, `repo list`, `repo remake` or `repo export`, and every command names
the environment `environment`.

## Status values

| command | status when done | status otherwise |
|---|---|---|
| `repo add` | `added` | `refused` · `failed` · `unavailable` |
| `repo remove` | `retired` | `refused` · `failed` · `unavailable` |
| `repo list` | `listed` | `refused` · `failed` · `unavailable` |
| `repo remake` | `made` | `refused` · `failed` · `unavailable` |
| `repo export` | `exported` | `refused` · `failed` · `unavailable` |

## Exit codes

The same for every command, and the same as `sbom make`. `code` in the result line equals the exit code.

| code | meaning | status |
|---|---|---|
| `0` | done | the "done" status above |
| `1` | failed | `failed` — something went wrong while doing it (a file that cannot be written, a source that cannot be read, a run that did not finish) |
| `2` | refused | `refused` — bad arguments, no `STRATA_VAULT`, no registry, unknown or already registered or retired target, remote address |
| `3` | cannot make | `unavailable` — not possible here and now (no git or docker, docker daemon down, no checkout, nothing to export) |

## Files

All under `$STRATA_VAULT`. The hub reads them; only the core writes them.

| file | what |
|---|---|
| `$STRATA_VAULT/security/registry.yaml` | the targets; a file people also edit, changed line by line by `repo add` · `remove` |
| `$STRATA_VAULT/projects/<project>/security/inventory/<env>.yaml` | the list (inventory) of one project/env |
| `$STRATA_VAULT/projects/<project>/security/inventory/history/<env>.jsonl` | the list's history, appended only, one JSON line per change |
| `$STRATA_VAULT/.kb/security/sbom/<project>/<env>.cdx.json` | the latest SBOM `sbom make` / `repo remake` made (CycloneDX, not in git) |
| `$STRATA_VAULT/.kb/security/sbom/<project>/<env>.log.jsonl` | one line per SBOM made: `made_at`, `commit`, `committed_at`, `image`, `network`, `components`, `sha256` |
| `$STRATA_VAULT/security/matches/<day>.yaml` | the day's matches; each match carries `record_id`, the id of the source record it came from, and the records sit under `records` keyed by that id |

History line keys: `time` · `change` · `name` · `ecosystem` · `from_version` · `to_version` · `commit` · `baseline`

`change` values: `added` · `removed` · `changed`

`time` is UTC ISO 8601; `from_version` is null for `added`, `to_version` null for `removed`; `commit` is the SBOM's
source commit when the list came from an SBOM, else null; `baseline` is true on the lines of a list's first write,
where every item is recorded as `added`. Nothing is appended when a write changes nothing.
