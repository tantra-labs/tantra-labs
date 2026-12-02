# HANDOFF — tantra-labs

**Status**: Root Plan `0025` (**Crate Consolidation & Boundary Rationalization**, Phases `0–6`, `72 → 44` Crates) **COMPLETE (2026-12-01..02; recorded in [`docs/plans/README.md`](../docs/plans/README.md))**; Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–2 COMPLETE** across L0–L3 + **`tantra-ui-web` Derivatives Lab Atomic Design Suite** shipped; **Plan `0024` Phase 3 & Phase 4** next.
Date: 2026-12-02 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Plan `0025` Phase 6 + Plan `0019 P2.2` Complete & Plan `0025` Retired (`50 → 44` Crates, 2026-12-02)

- **ADR `0001 §4.2` Revision & Facade Retirement (`50 → 44` Rust Crates)**:
  - **Governance updates**: Revised [`docs/design/0001-crate-topology-audit-and-target.md`](../design/0001-crate-topology-audit-and-target.md) `§4.2`, [`.agents/rules/architecture-and-coupling.md`](rules/architecture-and-coupling.md) `§2.4`, [`.agents/AGENTS.md`](AGENTS.md) `§2.2`, and [`AGENTS.md`](../AGENTS.md) `§2.2` to adopt the **Boundary-Scoped Crate Convention** (single-crate domain repos carry the repo name; multi-crate workspaces expose explicit `-core`/`-store`/`-paper`/`-api` crates with zero umbrella facades).
  - **`tantra-agent` (`e31fea6`) & Plan `0019 P2.2`**: Relocated `UserMemory` (`crates/tantra-agent/src/memory/user.rs` → `crates/tantra-agent-core/src/memory/user.rs`, re-exported via `tantra_agent_core::{memory::UserMemory, UserMemory}`) and migrated `tests/user_memory_tests.rs` (7/7), dropped duplicated `audit.rs`/`error.rs`/`parser.rs`/`replayer.rs` facade files, retired `crates/tantra-agent/`, and updated `Cargo.toml` (`14 → 13`) & `README.md`.
  - **Retired Remaining 5 Zero-Consumer Facades**: `tantra-market` (`be06375`, `7 → 6`), `tantra-exec` (`5f33b5b`, `9 → 8`), `tantra-runtime` (`237f1c2`, `9 → 8`; migrated `tantra-runtime-backtest/tests/backtest_tests.rs` onto `tantra-agent-replay` & `tantra-runtime-strategy/tests/runner_risk.rs` onto `tantra_core::PriceBand` + `tantra_market_finance::InstrumentRules`), `tantra-ffi` (`e9354f8`, `3 → 2`), and `tantra-ui` (`1c9aeed`, `5 → 4`).
  - **Verification**: Workspace crate total verified = **44**; `rg "#\[cfg\(test\)\]"` across `src/` = 0 code hits; `rg "f32|f64|Utc::now|SystemTime::now|Instant::now"` in `memory/user.rs` = 0; `scripts/check-api-paths.sh` OK; `cargo fmt --all --check`, `make check`, `make clippy`, and `make prod` green on all 6 modified workspaces; sequential `--profile prod` tests green across `tantra-exec`, `tantra-market` (+15 doctests), `tantra-agent` (`user_memory_tests` 7/7, `dependency_rules` R1–R4 1/1), `tantra-ffi` (`make test` + `maturin develop --profile prod` + `pytest` 544/544), `tantra-runtime` (`backtest`/`strategy`/`testing`/`actors`/`jobs`/`persistence`/`api --all-features`/`api-rest`), `tantra-ui` (`ui-core`/`ui-api-wasm --features browser`/`tui` + `tantra-cli` `dossier_cli_test` 3/3, `live_scan_test` 4/4, `study_loop_test` 3/3, `unit_tests` 46/46 with `.venv/bin` on `PATH`); `wasm32-unknown-unknown --profile prod` green on `tantra-core`, `tantra-risk`, `tantra-exec-core`+`exec-paper`, `tantra-market-indicators`, and `tantra-ui-api-wasm --features browser`; `tantra-ui-web` (`tsc`, `lint`, `vitest` 251/251, `next build` 16/16) and `tantra-docs` (`mkdocs build --strict`) green.
  - **Closure**: Retired active `docs/plans/0025-crate-consolidation-and-boundary-rationalization.md` into [`docs/plans/README.md`](../docs/plans/README.md) (`## Implemented Plans`).

## Prior Batches (2026-11-28..2026-12-02, collapsed per `.agents/rules/handoff-hygiene.md`)

- **Plan `0025` Phase 5 + `0019 P4.1` (`57 → 50`, 2026-12-02)**: Moved `Decimal` India `segments`/`statutory` cost tables into `tantra-ledger::journal` (fixing L1→L2 DAG inversion) and unified `tantra-ledger` (`1631948`); folded `tantra-exec-slicer` → `tantra-exec-router::slicer` (`95fd78e`); feature-gated `tantra-runtime-api::client` (`1ed3517`); updated consumers (`e6fa36e`, `35a7e89`, `222df6c`, `cb55d99`); retired implemented plans (`data 0009` `c877cef`, `agent 0018/0020` `35a7e89`, `ui 0010` `cb55d99`).
- **Plan `0025` Phases 0–4 (Tier A: `72 → 57`, 2026-12-01..02)**: `tantra-runtime` `dc8aa6e`/`6bbf0a5`, `tantra-market` `115e40e`/`9f8f9b3`, `tantra-agent` `c0f767a`/`f2aae91`/`fc3cbd1`, `tantra-runtime` `9e6cfeb`/`1f4107b`, `tantra-ui` `b26dc04`/`fbe6bd6`, `tantra-ui-web` `30982b9`.
- **Derivatives Lab (`tantra-ui-web`, 2026-11-30) & Plan `0024` Phases 0–2 (2026-11-28..30)**: Atomic `Options Lab` + `Futures Lab`; L0–L3 (`tantra-core` `f09f7ef`, `tantra-data` `e2a8465`/`07d148e`, `tantra-ledger` `fe0d650`, `tantra-risk` `191ee34`, `tantra-market` `eca937b`, `tantra-exec` `5a2f242`, `tantra-agent` `0022`, `tantra-runtime` `0014`).

## Immediate Next Step
1. **Plan `0024` Phase 3**: `tantra-ffi` Plan `0006` (`v12` wheel codegen + portfolio/dossier/cashflow bindings) and `tantra-strategies` Plan `0007` (UC1–UC3 runnable manifests).
2. **Plan `0024` Phase 4 (`tantra-ui-web` Plan `0019` Phases 1, 2 & 3B + `tantra-ui` Plan `0012`)**: Build the UC1–UC3 `ResearchDossier` Atomic Design workbench (`gap 0088`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
