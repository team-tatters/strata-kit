# backend.go-service enforcement

The profile's convention (`../convention.md`) makes a layer a directory under `internal/` and a concern a package
inside it. What imports can show is checked by `depguard`:

- `.golangci.yml.template`: six rules, one per layer. Replace `{{MODULE}}` with the module path from `go.mod`
  (`python3 tools/install_checks.py <project> --set MODULE=<path> --apply` does it and writes `.golangci.yml`).
  - `kit` imports nothing of the module, `platform` only `kit`.
  - A `dataservice` package never imports another, a `coordinate` package never imports another, a `usecase` package
    never imports another; none of them imports a layer above it.
  - `handler` imports `usecase` only. Nothing under `internal/` imports `cmd`.
- Checked on a real tree on 2026-12-12 (golangci-lint 2.15, a tree a measurement run laid out by this convention:
  four data services, six use cases, handlers): no finding. With one import added by hand each, a data service
  importing another, a use case importing another and a handler importing a data service were all reported.
- `.golangci.rolefiles.yml.template` (`--choice depguard-rolefiles`): for a project that keeps one package per domain
  with role files (`store.go`, `command.go`, `query.go`, `usecase.go`, `http.go`). Only `usecase.go` and `http.go`
  import another module package. Checked on a real tree on 2026-12-10.
- Not checked: what the compiler already stops (a lowercase store used from another package, an import cycle), and
  two services of one package using each other. Review and the package's tests carry the second.
- `python3 -m kb enforce run --family layers --count-regex '\(depguard\)' -- golangci-lint run ./...` counts layer
  findings alone. CI keeps the full check: `go vet ./... && golangci-lint run ./... && go test ./...`.
