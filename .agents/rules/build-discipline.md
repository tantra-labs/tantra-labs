# Rule: Build & Profile Discipline (prod invariant, binding)
Binding for every orchestrator and subagent.

1. **Canonical profile is `prod`** (`target/prod`; `opt-level=3`, thin LTO, `strip="symbols"`). Candle GGUF inference, the Arrow bridge and the SEBI risk engine depend on it; `dev` builds are never what the user tests.
2. **Forbidden**: bare `cargo build|check|clippy|test|run` (they fill `target/debug`); any `--release` (fills `target/release`); `maturin develop` without `--profile prod`; `trunk build --release` without `--cargo-profile prod`. Configure `rust-analyzer` with `check.extraArgs = ["--profile", "prod"]` so IDE flycheck doesn't rebuild `dev`.
3. **Use**: `make prod` (build), `make test` / `cargo test -p <crate> --test <bin> --profile prod` (test), `make check` (`cargo check --workspace --profile prod`), `make clippy` (`... --all-targets --profile prod -- -D warnings`), `maturin develop --profile prod`, `trunk build --release --cargo-profile prod`. Workspace-wide from the root, per-repo via `make -C <repo> ...`.
4. **End of turn**: before finishing any turn, declaring a task done or updating `HANDOFF.md` for Rust-modifying work, run `make prod` (or `make -C <subrepo> prod`). A stale `target/prod/` while claiming completion violates reporting integrity.
