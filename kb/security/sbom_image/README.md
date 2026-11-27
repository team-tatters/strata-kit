# sbom_image — one commit in, one standard CycloneDX file out

An image the security core builds on the machine that uses it and runs once
per repository. It gets the content of one commit at `/src` (read-only) and
writes `/out/sbom.cdx.json`. Nothing of the repository is installed, built or
run, and the image is never pushed anywhere.

The file needs no tool-specific property to be read:

| What | Where in the file |
|---|---|
| repository and commit | `metadata.component` — `name` is `owner/repo`, `version` the commit |
| commit time | `metadata.component.pedigree.commits[0].committer.timestamp` |
| the repository's own packages (one per manifest a person writes) | `metadata.component.components` |
| dependencies from outside | `components` |
| direct dependencies | what the repository or one of its packages points at in `dependencies` |
| packages whose direct dependencies are not settled | `compositions` with `aggregate: "unknown"`; settled ones are `"complete"` |
| the lock file or `go.mod` a component was read from | `evidence.occurrences[].location`, relative to the repository |

Two runs on the same input give the same bytes except for the one line
`metadata.timestamp`. `serialNumber` is a fingerprint of the content.

## Build and run

```sh
docker build -t strata-sbom:<tag> kb/security/sbom_image

docker run --rm --network none --read-only --tmpfs /tmp \
  --cap-drop ALL --security-opt no-new-privileges \
  -v <folder with the commit's content>:/src:ro -v <output folder>:/out \
  -e SBOM_REPO=<owner/repo> -e SBOM_COMMIT=<40 hex> -e SBOM_COMMITTED_AT=<RFC 3339> \
  strata-sbom:<tag>
```

The image runs as user 65532. Where the output folder must belong to the
caller, pass `--user "$(id -u):$(id -g)"`; the script needs no account entry.

| Environment variable | Meaning |
|---|---|
| `SBOM_REPO` | repository name, `owner/repo` |
| `SBOM_COMMIT` | the commit, full lowercase hash |
| `SBOM_COMMITTED_AT` | its commit time, RFC 3339 |
| `SBOM_NETWORK` | `on` when the run has network access. Only an input with Go modules needs it |
| `GOPROXY`, `GOSUMDB` | optional, handed to `go` as they are unless they carry a login |

No other variable is read, and none is a credential.

| Exit code | Meaning |
|---|---|
| 0 | made. One line of JSON on stdout says what: component counts, each package with its state, whether the input needs the network |
| 1 | failed (the generator failed, or the input has no manifest at all) |
| 2 | refused: bad or missing facts, output inside the input |
| 3 | the input has Go modules and there is no `go` command (cannot happen inside the image) |
| 4 | the input has Go modules and `SBOM_NETWORK` is not `on`. Nothing was made; run again with the network |

Go modules are listed by `go list -deps` and `go mod graph`, which fetch
modules from the module proxy. `go` runs behind `libexec/go`, which lets those
two calls through and refuses everything else; a refused call fails the run.

## What is read, and by whom

The components come from the generator, cdxgen, run with Node's permission
model: it can read, write only its work folder under `/tmp`, and start no
program except `go` for Go inputs. This folder's code adds no component. It
reads the manifests as text for what the generator leaves out:

| Manifest | Direct dependencies come from | Also filled in from text |
|---|---|---|
| `package-lock.json`, `npm-shrinkwrap.json` | each `package.json` (workspace members too): `dependencies`, `devDependencies`, `optionalDependencies` | — |
| `pnpm-lock.yaml` | each importer's `package.json`; versions from the lock file's `importers` | the generator leaves out `devDependencies` |
| `go.mod` | `require` lines without `// indirect`, per module | which `go.mod` files list a module |
| `Cargo.lock` | each `Cargo.toml` (`dependencies`, `dev-dependencies`, `build-dependencies`, per target) | edges between crates locked in several versions |
| `uv.lock` | each `pyproject.toml` (`project.dependencies`, optional and group dependencies) | the generator leaves out all direct ones |
| `yarn.lock`, `poetry.lock`, `pdm.lock` | not worked out: the package is `unknown` | — |
| `build.gradle`, `build.gradle.kts`, `pom.xml` | the build tool is not run: the package is `unknown` and has no components | — |

When a written dependency has no component in the generator's output, none is
made up: the package becomes `unknown`.

Not done here: `gradle.lockfile` is not read (the generator does not read it
without running Gradle). A `package.json` without a lock file is ignored. Go
is listed for linux/amd64 without cgo; private Go modules cannot be fetched.
A `go.mod` that asks for a newer Go than the image has fails the run.

## Pins

Change a pin only to a release at least two weeks old, and update this table.

| What | Version | Released / pushed |
|---|---|---|
| base image `node` | `22.23.3-bookworm-slim@sha256:3ed98443660ff48413b5af19ecefce3b9d50845a901a43420d47cc63a9fddbe9` | 2026-10-21 |
| Go, copied from `golang` | `1.26.9-bookworm@sha256:d9c68c2c51161e12fd77e4c6320687c9cd86e1af1e3ad6e6cd63ff970641453c` | 2026-10-08 |
| `@cyclonedx/cdxgen` | 12.9.0 | 2026-10-22 |
| `yaml` | 2.9.1 | 2026-09-11 |
| `@iarna/toml` | 2.2.5 | 2020-04-22 |

`.npmrc` keeps install scripts and optional native add-ons out.

## Tests

```sh
cd kb/security/sbom_image && npm ci && npm test
```

They run without a container, on fixtures (files with a `.fx` suffix) and a
file-based Go module proxy under `test/fixtures`; nothing leaves the machine.
The Go tests are skipped on a machine without `go`. Needs Node 22.13 or later.
