---
paths: ["**/*.rs","**/Cargo.toml","**/Makefile","**/tests/**","**/*.py"]
---
# Testing, TDD & Gates (binding)
1. Tests live ONLY in `tests/` parallel to `src/` (Rust `crates/<crate>/tests/*.rs`; Python package `tests/`): unit, integration, property, fuzzers, helpers. No `#[test]`/`#[cfg(test)]` in `src/**/*.rs`, no test functions in Python library modules. Zero exceptions; supersedes submodule mentions of `src/tests/`.
2. TDD: for every change/bug fix write the failing test in `tests/` first, then the minimal `src/` fix, then refactor green.
3. Coverage: architectural CI guards (`dependency_rules.rs`) mandatory, never disabled/weakened; property tests (proptest/hypothesis) for decimal quantization, tick rounding, FIFO lots, OMS transitions, rate limiters; golden vectors for broker binary protocols, statutory charge notes, Rust<->Python FFI parity, deterministic LLM prompt replay; security regression tests with explicit negatives (auth middleware, tenant isolation on `/ws/chat` `/profile` `/portfolio`, `POST /orders` idempotency, risk-gate fail-closed).
4. Gates: Rust `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make check`, `make test`, `make prod`. Python `ruff check .`, `ruff format --check .`, `mypy --strict`, `pytest -v`. `tantra-ffi`: `cargo check --workspace --profile prod`, `maturin develop --profile prod`, `pytest -q`. `tantra-ui-web`: `npx tsc --noEmit`, `npm run lint`, `npx vitest run`, `npm run build`. `tantra-docs`: `mkdocs build --strict`.
5. OOM fallback: if the `tantra-runtime-api-rest` full test-bin LTO link is SIGKILLed (15 GiB), run `make check` + targeted `cargo test -p <crate> --test <bin> --profile prod` and record the exact command.
