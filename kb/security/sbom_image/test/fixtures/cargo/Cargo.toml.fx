[package]
name = "fixture-cargo"
version = "0.1.0"
edition = "2021"

[dependencies]
digest = "0.10"
indexmap = "2"

[dev-dependencies]
old-hash = { package = "hashbrown", version = "0.12" }

[build-dependencies]
cc = "1"
