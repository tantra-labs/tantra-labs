---
paths: ["**/*.rs","**/Cargo.toml","**/Makefile"]
---
# Build & Profile (binding)
- Canonical profile is `prod` (`target/prod`; opt-level 3, thin LTO, strip symbols). Candle GGUF, Arrow bridge and SEBI risk engine depend on it.
- FORBIDDEN: bare `cargo build|check|clippy|test|run`; any `--release`; `maturin develop` without `--profile prod`; `trunk build --release` without `--cargo-profile prod`. rust-analyzer: `check.extraArgs = ["--profile","prod"]`.
- USE: `make prod`, `make test` / `cargo test -p <crate> --test <bin> --profile prod`, `make check`, `make clippy` (`--all-targets --profile prod -- -D warnings`), `maturin develop --profile prod`, `trunk build --release --cargo-profile prod`. Per repo: `make -C <repo> ...`.
- End of any Rust-modifying turn (before done/HANDOFF update): run `make prod` (or `make -C <subrepo> prod`). A stale `target/prod/` while claiming completion violates reporting integrity.
