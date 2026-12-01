# HANDOFF — tantra-labs

**Status**: Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–2 COMPLETE** across L0–L3 (`tantra-core` `0007`, `tantra-data` `0012`, `tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`+`0018`, `tantra-exec` `0005`, `tantra-agent` `0022`, `tantra-runtime` `0014`), **`tantra-ui-web` Derivatives Lab Atomic Design Suite (`Options Lab` & `Futures Lab`)** **SHIPPED & VERIFIED**, and Root Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) (**Crate Consolidation & Boundary Rationalization: `72 → 58` Tier A / `58 → 45` Tier B**) **Phases 0–3 COMPLETE (2026-12-01..02)**.
Date: 2026-12-02 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Plan `0025` Phase 3 Complete (`tantra-runtime` `12 → 10`, 2026-12-02)

- **Executed Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) Phase 3 (`P3.1` + `P3.2`)** (`tantra-runtime` `6bbf0a5`, `tantra-agent` `fc3cbd1`):
  - **`P3.1`**: Folded `tantra-runtime-config` into `tantra-runtime-strategy::config` (`config/{mod.rs,presets.rs,presets/*.toml}`), moved tests (`config_{configs,presets,risk_toml,unit_tests}.rs` + `tests/golden/`), removed the unused `tantra-runtime-config` edge from `tantra-runtime-testing`, and repointed `tantra-runtime-api-rest` + `tantra-runtime-api` doc pointers.
  - **`P3.2`**: Folded `tantra-runtime-enhancer` into `tantra-runtime-backtest::enhancer`, moved `tests/enhancer_unit_tests.rs`, added `rand`, `rand_distr`, `rayon`, `statrs` to `tantra-runtime-backtest`, re-exported `config` and `enhancer` on `tantra-runtime` facade, and dropped dead `tantra-runtime-{config,enhancer}` entries from `tantra-agent/Cargo.toml`.
  - **Verification**: `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `tantra-runtime-strategy`, `tantra-runtime-backtest`, `tantra-runtime-api`, `tantra-runtime-testing`, `tantra-runtime`, `tantra-runtime-api-rest` (`bootstrap` 18/18, `rest_backtest_l2` 4/4, `rest_backtest_l2_parquet` 2/2), `make prod` (`tantra-runtime` + `tantra-agent`), `tantra-agent-chat` `dependency_rules` (1/1), and `cargo check --workspace --profile prod` (`tantra-agent`, `tantra-ffi`, `tantra-ui`) all green.

## Prior Batches (2026-11-28..2026-12-01, collapsed per `.agents/rules/handoff-hygiene.md`)

- **Plan `0025` Phases 0–2 (2026-12-01)**: Phase 0 (`tantra-runtime` `dc8aa6e`: `P0.1` `runtime-testing` dev-only, `P0.2` drop `runtime-actors` from `enhancer`), Phase 1 (`tantra-market` `10 → 7`: `115e40e`, `9f8f9b3`, `tantra-runtime` `9e6cfeb`, `tantra-agent` `f2aae91`), Phase 2 (`tantra-agent` `18 → 14`: `c0f767a`, `tantra-runtime` `1f4107b`, `tantra-ui` `b26dc04`).
- **StockMojo-Inspired `Options Lab` & `Futures Lab` Dual-Mount Atomic Suite (`tantra-ui-web`, 2026-11-30)**: Pure-`Decimal` `options-lab.ts` + `futures-lab.ts`, 16 Atomic Design components, and upstream provider gaps `tantra-data 0037`, `tantra-market 0020`, `tantra-runtime 0046`.
- **Root Plan `0024` Phases 0–2 (2026-11-28..30)**: Landed `tantra-core` v12 (`f09f7ef`), `tantra-data` (`e2a8465`/`07d148e`), `tantra-ledger` (`ebe0c4f`/`95e7f15`/`fe0d650`), `tantra-risk` (`86f765d`/`191ee34`), `tantra-market` (`b582ae5`/`b35712d`/`eca937b`), `tantra-exec` (`cebb4ba`/`5a2f242`), `tantra-agent` (`plan 0022`), and `tantra-runtime` (`plan 0014`).

## Immediate Next Step
1. Continue **Root Plan `0025` Phase 4 (`tantra-ui` & `tantra-ui-web-wasm`: `11 → 5`)** or **Root Plan `0024` Phase 3 & Phase 4**:
   - **Plan `0025` Phase 4**: Fold `tantra-highlight`, `tantra-ui-charts`, `tantra-ui-assets`, `tantra-ui-client` → `tantra-ui-core` (`P4.1`), retire `tantra-ui-app` (`P4.2`), and unify `tantra-ui-web-wasm` + `tantra-ui-api-wasm` (`P4.3`).
   - **Plan `0024` Phase 3**: `tantra-ffi` Plan `0006` (`v12` wheel codegen + portfolio/dossier/cashflow bindings) and `tantra-strategies` Plan `0007` (UC1–UC3 runnable manifests).
   - **Plan `0024` Phase 4 (`tantra-ui-web` Plan `0019` Phases 1, 2 & 3B + `tantra-ui` Plan `0012`)**: Repoint `portfolios-store.ts` to `/api/v2/portfolios` & retire `WatchlistResearch.tsx`/`portfolio-risk-math.ts` (`gap 0090`), wire `WorkspaceBus` `/api/v2/stream` + `AgentPane` → `/api/v2/acp` (`gap 0089`), and build the UC1–UC3 `ResearchDossier` views (`gap 0088`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo test binaries one by one sequentially.
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
