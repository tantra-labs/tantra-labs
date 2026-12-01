# HANDOFF — tantra-labs

**Status**: Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–3 COMPLETE** across L0–L4 + `tantra-strategies` (L6) (`tantra-core` `0007`, `tantra-data` `0012`, `tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`+`0018`, `tantra-exec` `0005`, `tantra-agent` `0022`, `tantra-runtime` `0014`), **`tantra-ui-web` Derivatives Lab Atomic Design Suite (`Options Lab` & `Futures Lab`)** **SHIPPED & VERIFIED**, and Root Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) (**Crate Consolidation & Boundary Rationalization: `72 → 58` Tier A / `58 → 45` Tier B**) **Phases 0–2 COMPLETE (2026-12-01)**.
Date: 2026-12-01 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batches (2026-12-01)

- **Root Plan `0025` Phase 0 complete**: `tantra-runtime` dependency hygiene (`tantra-runtime-testing` → dev-dep of `api-rest`; unused `tantra-runtime-actors` dropped from `enhancer`).

- **Root Plan `0024` Phase 3 complete (2026-12-01)**: `tantra-ffi` plan `0006` (`5e16d0a`/`d12e19f`/`de8911c`) and `tantra-strategies` plan `0007` (`cccff4e`): SDK `on_cashflow` + `PortfolioBaseline`, UC1–UC3 strategies `QvmDiversifiedLumpSum` / `DefinedRiskVerticalSpread` / `MonthlySipSwingCoreSatellite` + manifests (489 tests green). Follow-ups closed the same day: `tantra-strategies` gaps `0011` (shared sizing, `7351573`) and `0020` (`PortfolioPort`, `BasketWheelSdkBridge`, UC1–UC3 `catalog_steps` twins, `4e54987`); `tantra-ffi` gap `0013` (`tantra.funding`, `Strategy.on_cashflow`, deposits, `e609f07`) with `tantra-examples` `run_portfolio_backtest(cashflows=)` (`72f5248`).

- **Root Plan `0025` Phase 1 complete (2026-12-01)**: `tantra-market` `10 → 7` crates. `pricing` and `normalizer` now live in `tantra-market-finance`, and `signals` in `tantra-market-indicators`; the facade keeps `tantra_market::{pricing, normalizer, signals}` (`115e40e`, runtime `9e6cfeb`, agent `f2aae91`). fmt, clippy `-D warnings`, finance/indicators/facade tests, the `wasm32` check and `make prod` (market + runtime) are green.

- **Root Plan `0025` Phase 2 complete (2026-12-01)**: `tantra-agent` `18 → 14` crates. `prompt` now lives in `tantra-agent-core::prompt`, `plugins` in `tantra-agent-tools::plugins`, and `forecast`/`panel` in `tantra-agent-analytics` (`c0f767a`, runtime `1f4107b`). Agent Coupling Gate, clippy `-D warnings` and `make prod` (agent, runtime, ui) are green.

- **Root Plan `0024` Phase 4 in progress (2026-12-01)**: `tantra-ui-web` plan `0019` Phases 1–2 done. Portfolios live in runtime `/api/v2/portfolios` (`tantra-runtime` plan `0015` A/B `c4da8c1`: document metadata, cash ledger, order blotter; ui-web `e4501d9`). AgentPane runs over caller-bound ACP (`tantra-agent` `b9db2ba` `SessionBinder`, `9b3dca0` `session/load`; runtime `5941de6`/`71a222e`; ui-web `5d966e9`) and renders every `DisplayBlock`; live `/api/v2/stream` dossier events open the Research tab (`381cc34`). Root gap `0031` closed. **Restart the runtime on :8000** to pick up portfolio migration 009/010 and the ACP changes.

## Prior Batches (2026-11-28..2026-11-30, collapsed per `.agents/rules/handoff-hygiene.md`)

- **StockMojo-Inspired `Options Lab` & `Futures Lab` Dual-Mount Atomic Suite (`tantra-ui-web`, 2026-11-30)**: Pure-`Decimal` `options-lab.ts` + `futures-lab.ts`, 16 Atomic Design components (6 Atoms, 8 Molecules, 2 Dual-Mount Organisms `OptionsLabWorkbench` & `FuturesLabWorkbench`), and upstream provider gaps `tantra-data 0037`, `tantra-market 0020`, `tantra-runtime 0046`.
- **Root Plan `0024` Phases 0–2 (2026-11-28..30)**: Landed `tantra-core` v12 `ResearchDossier` / `VerificationReceipt` / `CashFlowSchedule` / `FeeSchedulePort` (`f09f7ef`), `tantra-data` NSE F&O master + classifications (`e2a8465`/`07d148e`), `tantra-ledger` `GroupBounds` / `ConcentrationDelta` / `multi_period_cashflow_optimize` / `xirr` (`ebe0c4f`/`95e7f15`/`fe0d650`), `tantra-risk` `OptionsSuitabilityGate` & `PortfolioConcentrationGate` (`86f765d`/`191ee34`), `tantra-market` `IndiaFeeSchedule` (incl. MCX/CDS `b582ae5`) & `evaluate_option_structure` (`b35712d`/`eca937b`), `tantra-exec` `deposit_cash` & basket margin (`cebb4ba`/`5a2f242`), `tantra-agent` unified `ToolCatalog` + 4 specialist `AgentSpec`s (`plan 0022`), and `tantra-runtime` SQLx `/api/v2/portfolios`, `/api/v2/research/dossiers`, `/api/v2/mcp`, `/api/v2/stream` `research` channel, and `CashFlowSchedule` backtest (`plan 0014`).

## Immediate Next Step
1. **Verify root gap `0033`** (`docs/gaps/0033-research-risk-and-basket-verification.md`): manual checks of the Risk tab, the dossier risk panel and basket staging, plus the stopped runs (`make -C tantra-runtime test prod`, dossier E2E UC1 on an idle machine). Landed 2026-12-01: ui-web plan `0019` Phase 3B and gap `0088` (dossier views, E2E, basket staging over new runtime `POST /orders/basket` `11ea68d`, inline backtest runs, shared risk panel), runtime gap `0050` closed (`a8b1fc5`, `2bf8abe`) and ui-web gaps `0081`/`0090` item 3 (`cc44433`). Rebuild `tantra` (tantra-ui) and restart :8000 to serve the new routes. Then `tantra-docs` plan `0007` (Phase 5). `tantra-ui` plan `0012` is being worked in another session; its gap `0013` (`--approval-queue` flag) is open.
2. Or **Root Plan `0025` Phase 3** (`tantra-runtime`: `12 → 10`).
3. Open follow-ups from this batch: `tantra-ui-web` gaps `0090` (fee dedup in `indian-charges.ts`) and `0091` (ACP approvals), the `t21-5` E2E spec still mocking `/api/chat` (see gap `0033`), `tantra-agent` gap `0028` (ACP images / tool I/O), `tantra-runtime` gaps `0047` (research step progress) and `0051` (dossier re-verify route), `tantra-core` gap `0013` (dossier display fields).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo test binaries one by one sequentially.
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
