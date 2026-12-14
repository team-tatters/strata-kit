---
title: Go CLI · daemon conventions
status: ready   # draft | ready — only ready pages are published
translated_from: 4c7f91b2d786
---

# Go CLI · daemon conventions

## Summary

This page is for anyone building a command-line tool or a long-running daemon in Go who wants to look up how to divide packages and what guards the boundaries. The profile is `cli.go`, and it is active: there is a record of its checker being run on a real project (a Go daemon with several binaries). That record comes from running the checker by hand, not from CI, and it shows the number of violations going down over time.

Instead of the six layers of a backend service, a CLI or daemon uses the shape **entry point → core → adapters**. The `cli` layer set (Core, Adapter, Entry) in the kit's rules file is the source of truth for this shape. The idea is the same. Adapters (files, network, external processes, storage) do plain handling only, core packages combine them to do the work, and one place, `cmd/<binary>`, picks the implementations and wires them together. The core defines what it needs as small interfaces (ports) of its own and does not know the adapters. Adapters do not know each other either.

Boundaries are guarded by the compiler (no import cycles), `internal/`, and the profile's depguard template. Go conventions for names, errors and formatting are the same as in [Go service conventions](go.md), which links on to the official documentation.

## Table

What each package does:

| Place | What it does | What it may import |
|---|---|---|
| `cmd/<binary>` | Parsing flags, reading configuration, creating and injecting adapters, handling signals, exit codes | Anything |
| `internal/<feature>` (core) | The work itself. Defines the outside capabilities it needs as small interfaces of its own | Other core packages, the standard library |
| `internal/adapters/<name>` | Connections to the outside such as files, network, processes and storage; plain handling only | Types the core defines, the standard library |

The profile's depguard template (`.golangci.yml.template`) enforces these two rules:

| Rule | What it blocks |
|---|---|
| `adapters-stay-apart` | An adapter importing another adapter or `cmd` |
| `core-has-no-adapters` | An `internal/` package that is not an adapter importing an adapter or `cmd` |

`cmd/` has no rule, because it is the place that picks and wires the adapters.

## Notes

**Keep `main` thin.** `cmd/<binary>` is a place for wiring, not for doing the work. No check rule covers it, so once work piles up there, the boundaries stop being visible. In a project that uses this profile, the largest binary package did grow to tens of thousands of lines, and several of its files ended up calling adapters directly. Keep only flags, configuration, assembly, signals and exit codes in `main`, and move the rest to core packages under `internal/`. If several binaries use the same code, put it in `internal/` and have each `cmd/` use it from there.

**`os.Exit` only in `main`.** The core and the adapters return errors, and `main` decides the exit code. `os.Exit` skips `defer`, so calling it deep in the code means cleanup does not run.

**The daemon's lifetime.** Turn signals into `context` cancellation with `signal.NotifyContext`, and pass that `context` down to the core. Every long-running goroutine must end when the `context` is cancelled, and `main` waits for them to finish before exiting.

**Flags and subcommands.** If the standard `flag` package is enough, use it. Pick a library only when there are so many subcommands that you need help text and completion, and use only one per project.

**Logging.** Settle on one. For new code, the standard `log/slog`, which writes structured logs, is recommended. Core packages have a logger injected and do not create a global logger themselves.

**Platform-specific code.** Split implementations that differ by operating system with file-name suffixes (`_windows.go`, `_darwin.go`) or `//go:build` lines. Keep the platform-specific files for one feature in the same package, and define the shared interface on the core side. CI builds and tests on every supported operating system.

**Files shipped inside the binary.** Files such as templates, static pages and default configuration are embedded in the binary with `go:embed`. Keep embedded files next to the package that uses them.

**Tests.** `go test -race ./...` is the default, and tests that start several binaries together go in a separate directory (such as `e2e/`). Test files (`*_test.go`) are left out of the depguard rules by default (`"!$test"` in `files`), because tests may use adapters as test doubles. To check tests too, remove `"!$test"` from the rules.

**Adopting the checker.** Replace `{{MODULE}}` in the template with the module path from `go.mod` and save it as `.golangci.yml`. A project that keeps its adapters somewhere other than `internal/adapters/` only changes the paths in the two rules. The first run will show violations that were already there: sort them into ones to fix and ones to leave, with a reason for each, and then bring the number down. In CI, run `go vet ./... && golangci-lint run ./... && go test -race ./...`. The template is explained in the [enforcement template guide](../../../profiles/cli.go/enforcement/README.md).

**Recording the checker's results.** The template turns on only depguard, so wrapping it as `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '\(depguard\)' -- golangci-lint run ./...` counts only layer violations and leaves them in the vault. See [Wrap an existing checker](../../guides/wrap-an-existing-checker.md). Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. In a Claude Code session the plugin sets both values; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../../getting-started/01-install.md)).

**Cards.** This profile turns on no cards by default. For a tool without a database, decline storage cards such as "Soft delete only" in the adoption question and leave the reason.

**Markers.** They go in godoc comments without the `@`. An adapter records what it wraps with `// strata:adapter <library>`. A file's layer is written with the names of the `cli` set in the kit's rules file, as in `// strata:layer Core`, `// strata:layer Adapter`, `// strata:layer Entry`. What markers are is explained in [Layers and names](../../concepts/layers-and-naming.md).
