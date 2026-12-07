# Rule: Testing, TDD & Verification Gates (binding)
Binding for every orchestrator, subagent and PR in all `tantra-labs` repos.

## 1. Parallel test directory (ZERO EXCEPTIONS)
All unit, integration, property tests, fuzzers and helpers live in `tests/` parallel to `src/` (Rust: `crates/<crate>/tests/*.rs`; Python: package `tests/`). Any `#[test]`/`#[cfg(test)]` in `src/**/*.rs`, or test functions inside Python library modules, is forbidden. Submodule `AGENTS.md` mentions of `src/tests/` are superseded.

## 2. TDD (Red → Green → Refactor)
For every functional change/bug fix: write the failing test in `tests/` first (domain contract, security invariant or repro), then the minimal fix in `src/`, then refactor with tests green.

## 3. Required coverage
- **Architectural CI guards** (e.g. `dependency_rules.rs`) are mandatory; never disable or weaken them.
- **Property tests** (`proptest`/`hypothesis`): decimal quantization, tick rounding, FIFO lots, OMS transitions, rate limiters.
- **Golden vectors** in `tests/`: broker binary protocols, statutory charge notes, Rust↔Python FFI parity, deterministic LLM prompt replay.
- **Security regression tests** with explicit negatives: auth middleware, tenant isolation (`/ws/chat`, `/profile`, `/portfolio`), `POST /orders` idempotency, risk-gate fail-closed.

## 4. Gates before completion
| Ecosystem | Gates |
|---|---|
| Rust | `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make check`, `make test`, `make prod` |
| Rust OOM fallback | If the `tantra-runtime-api-rest` full test-bin LTO link is SIGKILLed (15 GiB), run `make check` + targeted `cargo test -p <crate> --test <bin> --profile prod` and record the exact command |
| Python | `ruff check .`, `ruff format --check .`, `mypy --strict`, `pytest -v` |
| `tantra-ffi` | `cargo check --workspace --profile prod`, `maturin develop --profile prod`, `pytest -q` |
| `tantra-ui-web` | `npx tsc --noEmit`, `npm run lint`, `npx vitest run`, `npm run build` |
| `tantra-docs` | `mkdocs build --strict` |
