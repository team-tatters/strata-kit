# cli.go enforcement

The profile declares `cmd → internal (ports/adapters by package)`: `cmd/` wires everything, adapters live one per
package under `internal/adapters/`, and every other `internal/` package is the core and its ports.

- `.golangci.yml.template`: depguard rules for that shape. Replace `{{MODULE}}` with the module path from `go.mod`.
  - `adapters-stay-apart` — a package under `internal/adapters/` imports neither another adapter nor `cmd`.
  - `core-has-no-adapters` — any other `internal/` package imports neither an adapter nor `cmd`.
  - `cmd/` has no rule: it is where adapters are chosen and injected.

  The rules key on `internal/adapters/` only, so a project without `internal/app` or `internal/domain` needs no change;
  a project that keeps adapters elsewhere edits the two globs and the denied prefix. depguard denies by import-path
  prefix, so an adapter split into sub-packages (`internal/adapters/x/y` importing `internal/adapters/x`) is reported
  too; allow it with an `allow` entry for that prefix in `adapters-stay-apart`. Test files (`*_test.go`) are left out
  of both rules by default (`"!$test"` in `files`, depguard v2): a test may use an adapter as a test double (a `mock`
  adapter), so the rules measure production imports alone. Delete `"!$test"` from a rule to check tests too.
- The template enables depguard only, so `python3 -m kb enforce run --family layers --count-regex '\(depguard\)' -- golangci-lint run ./...`
  counts layer findings alone. CI keeps the full check: `go vet ./... && golangci-lint run ./... && go test ./...`.
- Hook fast path: strata's `check-layer-violation.py` reads Go imports as a warning-level heuristic; CI is the verdict.
