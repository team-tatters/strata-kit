# Releasing a Go CLI — Prerequisites Travel with the Change

> Canonical: strata-kit `profiles/cli.go/docs/en/release.md` (2026-12-16, order 2026.12.16-01 task-05)

## Summary

- A change that adds a release prerequisite — a signing key, a toolchain version, a credential, a file the release step reads — carries, in the same order, the step that creates it and the check that proves it. Without them the release day is the first time anyone learns the prerequisite is missing.
- An order that ends in a release starts with a preflight task that runs the checks below. A failed check stops the release and becomes a task of its own; it is not fixed by hand on release day.

## Preflight checks

| Check | Command | Passes when |
|---|---|---|
| The toolchain matches go.mod | `go env GOVERSION GOROOT` and `go mod edit -json` (its `Go` and `Toolchain`) | the version is at least what go.mod asks for, and GOROOT is the install you meant — a version manager such as asdf can pin GOROOT in the shell |
| Dependencies build on that toolchain | `go build ./...` and `go vet ./...` with that `go` | both exit 0 — a newer Go can fail on a dependency the older one built |
| The GitHub account | `gh auth status` and `gh api user -q .login` | the login is the account that may release the repository; putting another install first on PATH can pick a `gh` logged in as someone else |
| The signing key | the private key file exists, is not empty and is mode 0600; the public key in the repository is not empty | all three hold |
| Prerequisites earlier changes added | the release order's list of prerequisites, each with its check | every check in the list passed |

## Where this came from

The Quilt 1.0.0-beta.19 release (2026-12-16) was blocked three times. A pull request had made a signed piece bundle a release prerequisite with no step that made the key, so the public key file was empty and the key was made for the first time on release day. main asked for go 1.26 while the machine's asdf default was 1.25.6, with GOROOT pinned by the shell. The Homebrew go 1.27.5 failed to build one dependency, and putting Homebrew first on PATH picked a `gh` logged in to another account.
