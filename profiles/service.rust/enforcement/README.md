# service.rust enforcement

The profile's convention (`../convention.md`) makes a layer a module path: `kit`, `domain`, `infra`, `app`, `api`.

- **In a Cargo workspace** the layers are crates, each `Cargo.toml` lists only the crates it may use, and the compiler
  holds the direction. Nothing to install.
- **In a single crate** the compiler does not hold the direction between the layer modules.
  `check_rust_layers.py.template` does: it reads every `.rs` file under `src/` and reports each `crate::<layer>` path
  the convention's table forbids (`kit` uses no other layer; `domain` may use `kit`; `infra` may use `kit`, `domain`;
  `app` may use `kit`, `domain` and never `infra`; `api` may use `app`, `infra`, `kit`), and a use case that references
  another domain's use case. `python3 tools/install_checks.py <project> --apply` writes it to
  `tools/strata/check_rust_layers.py` with `tests/strata_layers.rs`, a test that runs it, so `cargo test` carries the
  check.
- Checked on real trees on 2026-12-12 (five trees that measurement runs laid out by this convention, 40 to 64 files
  in layer modules): no finding. With one line added by hand each, `app` using `infra`, `domain` using `app`, `kit`
  using `domain` and a use case using another domain's use case were all reported, a path inside a comment was not,
  and `cargo test` failed on the violation and passed without it.
- Not checked: paths written through `super::`, re-exports that hide a layer behind another name, macros that build
  paths, and two services of one module using each other. Visibility (`pub(crate)`) and review carry those.
- The toolchain gate stays as it was (DEC-2026-10-22-01 of strata):

      cargo fmt --check && cargo clippy --no-deps -- -D warnings && cargo test
