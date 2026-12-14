# 0002 — One package per domain, split by role

Status: accepted

Each domain lives in `internal/<domain>` with role files: types, `store.go`, `command.go`/`query.go`, `usecase.go`,
`http.go`. A flow that needs another domain goes in `usecase.go` and calls that domain's `Query` or `Command`, never
its store. Handlers call use cases or queries, never stores.
