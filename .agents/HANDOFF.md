# HANDOFF — tantra-labs

**Status**: Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–3 COMPLETE** across L0–L4 + `tantra-strategies` (L6) (`tantra-core` `0007`, `tantra-data` `0012`, `tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`+`0018`, `tantra-exec` `0005`, `tantra-agent` `0022`, `tantra-runtime` `0014`), **`tantra-ui-web` Derivatives Lab Atomic Design Suite (`Options Lab` & `Futures Lab`)** **SHIPPED & VERIFIED**, and Root Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) (**Crate Consolidation & Boundary Rationalization: `72 → 58` Tier A / `58 → 45` Tier B**) **Phase 0 COMPLETE (2026-12-01)**.
Date: 2026-12-01 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Plan `0025` Phase 0 Complete (`tantra-runtime`, 2026-12-01)

- **Executed Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) Phase 0 (`P0.1` + `P0.2`)** in `tantra-runtime`:
  - **`P0.1`**: Moved `tantra-runtime-testing` from `[dependencies]` to `[dev-dependencies]` in `tantra-runtime/crates/tantra-runtime-api-rest/Cargo.toml` (only used in `tests/orders_gateway.rs`).
  - **`P0.2`**: Removed unused `tantra-runtime-actors` from `tantra-runtime/crates/tantra-runtime-enhancer/Cargo.toml` (0 `src/` imports).
  - **Verification**: `cargo fmt --check`, `make check`, `make prod`, `cargo clippy -p tantra-runtime-enhancer -p tantra-runtime-api-rest --all-targets --profile prod -- -D warnings`, `cargo test -p tantra-runtime-enhancer --profile prod` (1/1), and `cargo test -p tantra-runtime-api-rest --test orders_gateway --profile prod` (2/2) all green.

- **Root Plan `0024` Phase 3 complete (2026-12-01)**: `tantra-ffi` plan `0006` (`5e16d0a`/`d12e19f`/`de8911c`) and `tantra-strategies` plan `0007` (`cccff4e`): SDK `on_cashflow` + `PortfolioBaseline`, UC1–UC3 strategies `QvmDiversifiedLumpSum` / `DefinedRiskVerticalSpread` / `MonthlySipSwingCoreSatellite` + manifests (489 tests green). Follow-ups closed the same day: `tantra-strategies` gaps `0011` (shared sizing, `7351573`) and `0020` (`PortfolioPort`, `BasketWheelSdkBridge`, UC1–UC3 `catalog_steps` twins, `4e54987`); `tantra-ffi` gap `0013` (`tantra.funding`, `Strategy.on_cashflow`, deposits, `e609f07`) with `tantra-examples` `run_portfolio_backtest(cashflows=)` (`72f5248`).

## Prior Batches (2026-11-28..2026-11-30, collapsed per `.agents/rules/handoff-hygiene.md`)

- **StockMojo-Inspired `Options Lab` & `Futures Lab` Dual-Mount Atomic Suite (`tantra-ui-web`, 2026-11-30)**: Pure-`Decimal` `options-lab.ts` + `futures-lab.ts`, 16 Atomic Design components (6 Atoms, 8 Molecules, 2 Dual-Mount Organisms `OptionsLabWorkbench` & `FuturesLabWorkbench`), and upstream provider gaps `tantra-data 0037`, `tantra-market 0020`, `tantra-runtime 0046`.
- **Root Plan `0024` Phases 0–2 (2026-11-28..30)**: Landed `tantra-core` v12 `ResearchDossier` / `VerificationReceipt` / `CashFlowSchedule` / `FeeSchedulePort` (`f09f7ef`), `tantra-data` NSE F&O master + classifications (`e2a8465`/`07d148e`), `tantra-ledger` `GroupBounds` / `ConcentrationDelta` / `multi_period_cashflow_optimize` / `xirr` (`ebe0c4f`/`95e7f15`/`fe0d650`), `tantra-risk` `OptionsSuitabilityGate` & `PortfolioConcentrationGate` (`86f765d`/`191ee34`), `tantra-market` `IndiaFeeSchedule` (incl. MCX/CDS `b582ae5`) & `evaluate_option_structure` (`b35712d`/`eca937b`), `tantra-exec` `deposit_cash` & basket margin (`cebb4ba`/`5a2f242`), `tantra-agent` unified `ToolCatalog` + 4 specialist `AgentSpec`s (`plan 0022`), and `tantra-runtime` SQLx `/api/v2/portfolios`, `/api/v2/research/dossiers`, `/api/v2/mcp`, `/api/v2/stream` `research` channel, and `CashFlowSchedule` backtest (`plan 0014`).

## Immediate Next Step
1. Continue **Root Plan `0025` Phase 1 (`tantra-market`: `10 → 7`)** or **Root Plan `0024` Phase 4** (then `tantra-docs` plan `0007`, which needs Phase 4 landed):
   - **Plan `0025` Phase 1**: Fold `tantra-market-pricing` + `tantra-market-normalizer` → `tantra-market-finance`, and `tantra-market-signals` → `tantra-market-indicators` (preserving Zero-I/O & `wasm32`).
   - **Plan `0024` Phase 4 (`tantra-ui-web` Plan `0019` Phases 1, 2 & 3B + `tantra-ui` Plan `0012`)**: Repoint `portfolios-store.ts` to `/api/v2/portfolios` & retire `WatchlistResearch.tsx`/`portfolio-risk-math.ts` (`gap 0090`), wire `WorkspaceBus` `/api/v2/stream` + `AgentPane` → `/api/v2/acp` (`gap 0089`), and build the UC1–UC3 `ResearchDossier` views (`gap 0088`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo test binaries one by one sequentially.
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
