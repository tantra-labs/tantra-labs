# Plan 0024: Autonomous, Portfolio-Aware, Verifiable Research & Trade Discovery Platform

**Status**: In Progress — Phase 0 complete 2026-11-28: L0 `tantra-core` plan 0007 (`f09f7ef`) and `tantra-data` plan 0012 (`e2a8465`/`07d148e`, Rust reader `tantra-market` `5fb22ae`); Phase 1 L1 done 2026-11-28: `tantra-ledger` plan 0007 (`ebe0c4f`/`95e7f15`/`fe0d650`) and `tantra-risk` plan 0004 (`86f765d`/`191ee34`); Phase 1 L2 done 2026-11-28: `tantra-market` plan 0007 (`b35712d`/`eca937b`) and `tantra-exec` plan 0005 (`cebb4ba`/`5a2f242`) — **Phase 1 complete**; Phases 2–5 open
**Date**: 2026-11-28
**Target Scope**: Platform-wide (`tantra-core`, `tantra-ledger`, `tantra-risk`, `tantra-market`, `tantra-exec`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`, `tantra-ui-web`, `tantra-strategies`, `tantra-data`, `tantra-docs`)
**Architecture Design**: [`docs/design/0007-autonomous-verifiable-portfolio-aware-research-and-ui.md`](../design/0007-autonomous-verifiable-portfolio-aware-research-and-ui.md)

---

## 0. Executive Summary & Objective

Enable both **in-process LLMs** (`tantra-agent-acp` / `tantra-agent-llm`) and **external LLMs** (Claude Code/Desktop, Gemini CLI/Antigravity, Cursor, Zed over MCP) to autonomously execute a verifiable, portfolio-aware quantitative research loop and populate the workstation **Research** tab with auditable calculations, charts, suitability checks, and risk-gated trade candidates across three canonical user journeys:

1. **UC1 — Lump-Sum Capital Deployment (`₹1,00,000`)**: *"I have 1 lakh, find me a good place to invest."*
2. **UC2 — Small-Capital Options Suitability & Trade Discovery (`₹10,000`)**: *"I have 10000 is that a good Options trade I can take?"*
3. **UC3 — Recurring Savings / SIP + Swing & Diversification (`₹10,000/month × 24 months`)**: *"Expecting 10000 monthly savings for 2 yrs find me swing/better diversified trade."*

Simultaneously, eliminate 9 cross-tier duplications (4× sizing math, 4× statutory fee schedules, 3× disconnected portfolio stores, 2× TS/Rust portfolio risk math, 2× MPO bounds setup, 2× MCP/chat tool registries, 2× WS chat/ACP transports, mock `WatchlistResearch.tsx`, and the 1,266-line `ExperimentalAnalysisTab` monolith).

---

## 1. Context & Cross-Tier Plans / Gaps Covered

### 1.1 Root Cross-Repo Gaps
- [`docs/gaps/0030-portfolio-state-fragmentation-across-ui-runtime-ledger.md`](../gaps/0030-portfolio-state-fragmentation-across-ui-runtime-ledger.md)
- [`docs/gaps/0031-mcp-chat-tool-split-and-external-agent-ui-blindness.md`](../gaps/0031-mcp-chat-tool-split-and-external-agent-ui-blindness.md)
- [`docs/gaps/0032-missing-cashflow-sip-simulation-and-options-capital-suitability.md`](../gaps/0032-missing-cashflow-sip-simulation-and-options-capital-suitability.md)

### 1.2 Per-Tier Plans & Gaps Matrix (L0 → L6)

| Tier | Repo | Plan | Gaps Owned | Key Deliverables & De-Duplication |
|---|---|---|---|---|
| **L0** | `tantra-core` | `0007` ✅ implemented (`f09f7ef`; [index](../../tantra-core/docs/plans/README.md)) | `0011`, `0012` ✅ closed ([closed index](../../tantra-core/docs/gaps/README.md)) | `ResearchDossier`, `VerificationReceipt`, `PortfolioImpactDelta`, `SuitabilityVerdict`, `CashFlowSchedule`, `OptionsCapitalCheck`, `FeeSchedulePort` |
| **L1** | `tantra-ledger` | `0007` ✅ implemented (`ebe0c4f`/`95e7f15`/`fe0d650`; [index](../../tantra-ledger/docs/plans/README.md)) | `0023`, `0024` ✅ closed ([closed index](../../tantra-ledger/docs/gaps/README.md)) | `Constraint::GroupBounds`, `ConcentrationDelta` (HHI, $N_{\text{eff}}$, Euler risk, anti-accumulation), `multi_period_cashflow_optimize`, `XIRR`/`MWRR`, `mpo.rs` dedup |
| **L1** | `tantra-risk` | `0004` ✅ implemented (`86f765d`/`191ee34`; [index](../../tantra-risk/docs/plans/README.md)) | `0016`, `0017` ✅ closed ([closed index](../../tantra-risk/docs/gaps/README.md)) | `OptionsSuitabilityGate` (lot notional, SPAN margin, fee-drag bps, IV break-even), `PortfolioConcentrationGate` (single-scrip & sector accumulation guard) |
| **L2** | `tantra-market` | `0007` ✅ implemented (`b35712d`/`eca937b`; [index](../../tantra-market/docs/plans/README.md)) | `0017` ✅ closed ([closed index](../../tantra-market/docs/gaps/README.md)); follow-up `0018` (MCX/CDS fees) | Canonical `FeeSchedulePort` adapter over `india::costs`, multi-leg exact-`Decimal` option payoff/break-even/theta surface, spread margin estimator |
| **L2** | `tantra-exec` | `0005` ✅ implemented (`cebb4ba`/`5a2f242`; [index](../../tantra-exec/docs/plans/README.md)) | `0013` ✅ closed ([closed index](../../tantra-exec/docs/gaps/README.md)); follow-up `0014` (paper SPAN margin) | `PaperExchange::deposit_cash` for SIP schedules, `BrokerExecutor::estimate_basket_margin`, buy-hedge-first multi-leg spread sequencer |
| **L3A** | `tantra-agent` | [`0022`](../../tantra-agent/docs/plans/0022-unified-mcp-acp-autonomous-research-and-dossier-workflow.md) | [`0022`](../../tantra-agent/docs/gaps/0022-unify-mcp-and-chat-tool-catalogs-and-remove-r4-deps.md), [`0023`](../../tantra-agent/docs/gaps/0023-wealth-options-and-sip-specialist-specs-and-publish-dossier-tool.md) | Unified `ToolCatalog` across MCP & ACP, R4 dependency cleanup in `tantra-agent-mcp`, `calc.rs` sizing/fee dedup, 4 specialist `AgentSpec`s + `publish_research_dossier` |
| **L3B** | `tantra-runtime` | [`0014`](../../tantra-runtime/docs/plans/0014-unified-portfolio-valuation-cashflow-backtest-and-mcp-dossier-hub.md) | `0040` (closed, see [index](../../tantra-runtime/docs/gaps/README.md)), [`0043`](../../tantra-runtime/docs/gaps/0043-portfolio-store-and-chat-scoping-follow-ups.md), [`0041`](../../tantra-runtime/docs/gaps/0041-networked-mcp-endpoint-and-live-research-dossier-store.md), `0042` (closed, see [index](../../tantra-runtime/docs/gaps/README.md)), [`0044`](../../tantra-runtime/docs/gaps/0044-cashflow-backtest-follow-ups.md) | Unify 3 portfolio worlds (`501` fix + SQLx SSOT), `/api/v2/mcp` + `/api/v2/research/dossiers` + `/api/v2/stream` WS push, `CashFlowSchedule` backtest engine |
| **L4** | `tantra-ffi` | [`0006`](../../tantra-ffi/docs/plans/0006-python-sdk-research-dossier-cashflow-and-mcp-client.md) | [`0012`](../../tantra-ffi/docs/gaps/0012-expose-cashflow-backtest-and-dossier-schemas-in-wheel.md) | Wheel schema codegen (`v12`), `tantra.client` portfolio/dossier/cashflow-backtest bindings, Python ACP/MCP helper |
| **L5A** | `tantra-ui` | [`0012`](../../tantra-ui/docs/plans/0012-research-dossier-core-view-models-and-tui-cli-parity.md) | [`0012`](../../tantra-ui/docs/gaps/0012-deduplicate-ui-core-sizing-fees-and-add-dossier-primitives.md) | Retire `tantra-ui-core` sizing/fee duplicates, add WASM-clean `ResearchDossierViewModel` & `PayoffCurvePrimitive`, TUI/CLI dossier rendering |
| **L5B** | `tantra-ui-web` | [`0019`](../../tantra-ui-web/docs/plans/0019-agent-populated-research-workbench-and-acp-unification.md) + Design [`0003`](../../tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md) | [`0088`](../../tantra-ui-web/docs/gaps/0088-research-tab-dossier-workbench-and-atomic-components.md), [`0089`](../../tantra-ui-web/docs/gaps/0089-workspace-bus-dossier-stream-and-acp-displayblock-bridge.md), [`0090`](../../tantra-ui-web/docs/gaps/0090-retire-mock-watchlist-research-and-ts-portfolio-risk-duplication.md) | Complete Research Tab Atoms/Molecules/Organisms, `WorkspaceBus` live `/api/v2/stream` hydration, `AgentPane` → ACP migration, retire `WatchlistResearch.tsx` & TS risk math |
| **L6** | `tantra-strategies` | [`0007`](../../tantra-strategies/docs/plans/0007-lump-sum-options-defined-risk-and-sip-swing-strategy-packs.md) | [`0019`](../../tantra-strategies/docs/gaps/0019-portfolio-aware-sip-swing-and-small-cap-options-templates.md) | Runnable verifiable strategy manifests for UC1 (`qvm_diversified_lumpsum`), UC2 (`defined_risk_vertical_spread`), UC3 (`monthly_sip_swing_core_satellite`), sizing dedup |
| **L6** | `tantra-data` | `0012` ✅ implemented (`e2a8465`; [index](../../tantra-data/docs/plans/README.md)) | `0035` ✅ closed ([closed index](../../tantra-data/docs/gaps/README.md)); follow-up `0036` (tick size / freeze qty) | NSE F&O bhavcopy contract master + lot sizes + index OHLCV (`NIFTY 50`, `INDIA VIX`) + point-in-time sector/industry & ETF projections |
| **L6** | `tantra-docs` | [`0007`](../../tantra-docs/docs/plans/0007-autonomous-research-use-cases-and-mcp-acp-guides.md) | [`0007`](../../tantra-docs/docs/gaps/0007-document-verifiable-research-workflows-and-external-mcp-ui-sync.md) | End-to-end guides for UC1–UC3 across in-process Copilot, Claude Code/Desktop, and Gemini CLI |

---

## 2. Bottoms-Up Implementation Phases & Dependencies

### Phase 0 — L0 Kernel Contracts & Data Foundations (`tantra-core` `0007`, `tantra-data` `0012`)
1. Land `ResearchDossier`, `UseCaseKind`, `VerificationReceipt`, `PortfolioImpactDelta`, `SuitabilityVerdict`, `CashFlowSchedule`, `OptionsCapitalCheck`, and `FeeSchedulePort` in `tantra-core` (`SCHEMA_VERSION` bump with frozen compatibility snapshot and `wasm32-unknown-unknown` check). **Done 2026-11-28** — `tantra-core` `f09f7ef`, `SCHEMA_VERSION` v12.
2. Land NSE F&O contract master + lot sizes + index bars + sector/ETF bridge projections in `tantra-data` so UC2 (`options_chain` / `fo_contracts`) and UC1/UC3 (`Sector` diversification) operate over real pinned Lakehouse v3 commits. **Done 2026-11-28** — `tantra-data` `e2a8465`/`07d148e` (`reference/instruments` NFO + indices, `market/bars` NFO/INDEX, `derivatives/open_interest`, `reference/classifications`), Rust `ClassificationsProjectionReader` `tantra-market` `5fb22ae`.

### Phase 1 — L1/L2 Domain Math, Suitability Gates & Fee/Sizing De-Duplication (`tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`, `tantra-exec` `0005`)
1. `tantra-ledger`: Add `Constraint::GroupBounds` (sector/asset caps), `compute_concentration_delta` (before/after HHI, $N_{\text{eff}}$, pairwise correlation, marginal Euler risk share), `multi_period_cashflow_optimize` (periodic deposits + `allocate_discrete` + carry-forward cash), and exact-`Decimal` `xirr` in `tantra-ledger-performance`. Deduplicate `mpo.rs::ordered_bounds`. **Done 2026-11-28** — `tantra-ledger` `ebe0c4f` (`Constraint::GroupBounds`, shared `constraints` module, `concentration::compute_impact_delta`), `95e7f15` (`multi_period_cashflow_optimize`), `fe0d650` (`xirr`/`xnpv`/`twrr_series`).
2. `tantra-market`: Expose canonical `FeeSchedulePort` over `india::costs` + multi-leg exact-`Decimal` option payoff/break-even/theta surface (`tantra-market-pricing` + `tantra-market-finance`). **Done 2026-11-28** — `tantra-market` `b35712d` (`IndiaFeeSchedule` / `ZeroFeeSchedule` / `estimate_structure_round_trip`), `eca937b` (`tantra-market-pricing::evaluate_option_structure`).
3. `tantra-risk`: Add `OptionsSuitabilityGate` (lot cost vs capital, spread vs naked margin, round-trip fee-drag bps cap, break-even vs IV move) and `PortfolioConcentrationGate` (single-scrip & sector accumulation breach refusal). **Done 2026-11-28** — `tantra-risk` `86f765d` (`evaluate_options_suitability` / `RiskEngine::check_options_suitability`), `191ee34` (`evaluate_concentration` / `RiskEngine::check_portfolio_concentration`, `ToolRiskHint::{LocalWrite, ExternalSideEffect}` + `McpToolAnnotations`).
4. `tantra-exec`: Add `PaperExchange::deposit_cash` (`SimExecutionPort::deposit_cash`) for SIP backtests, `BrokerExecutor::estimate_basket_margin`, and buy-hedge-first multi-leg spread ordering. **Done 2026-11-28** — `tantra-exec` `cebb4ba` (`estimate_basket_margin` / `BasketMarginEstimate`, `sequence_hedged_spread_legs`, `PaperExchange::deposit_cash` as an inherent method + `CashDeposit` tape rather than a `SimExecutionPort` method), `5a2f242` (Zerodha `/margins/basket`).

### Phase 2 — L3 Unified Portfolio SSOT, Cash-Flow Backtest & Unified MCP/ACP Dossier Hub (`tantra-agent` `0022`, `tantra-runtime` `0014`)
1. `tantra-runtime`: Replace `501` `/portfolio` + `f64` `portfolio_store.rs` with SQLx-persisted, `Caller`-scoped `PortfolioValuationService` joining held investments + OMS `SharedLedger` positions, serving `/api/v2/portfolios` and `/api/v2/portfolios/{id}/impact`.
2. `tantra-runtime-backtest`: Support `CashFlowSchedule` periodic deposits, multi-asset rotation manifests, whole-share rounding, carry-forward cash, and venue-accurate `FeeSchedulePort` charges.
3. `tantra-agent` + `tantra-runtime`: Unify `tantra-agent-mcp` and `tantra-agent-chat-tools` into one `ToolCatalog` (removing R4-violating deps from `tantra-agent-mcp/Cargo.toml` and deleting `calc.rs` sizing/fee copies); mount authenticated `/api/v2/mcp` + thin `mcp_stdio_server --runtime-url` bridge; add `publish_research_dossier` + `ResearchDossierStore` + `/api/v2/stream` `research_dossier` live broadcast; wire specialist `AgentSpec`s (`portfolio_auditor`, `capital_allocator`, `options_suitability_analyst`, `sip_swing_planner`).

### Phase 3 — L4/L6 Python Wheel & Runnable Strategy Packs (`tantra-ffi` `0006`, `tantra-strategies` `0007`)
1. Regenerate `tantra-ffi` schemas & Python bindings for `ResearchDossier`, `CashFlowSchedule`, `/portfolios`, and `/research/dossiers`.
2. Ship runnable, tested `tantra-strategies` manifests for UC1 (`qvm_diversified_lumpsum`), UC2 (`defined_risk_vertical_spread` + `liquid_index_etf_fallback`), and UC3 (`monthly_sip_swing_core_satellite`), retiring `tantra_strategies/strategies/sizing.py` duplicates.

### Phase 4 — L5 UI Atomic Components, Live Research Tab Hydration & De-Duplication (`tantra-ui` `0012`, `tantra-ui-web` `0019`)
1. `tantra-ui`: Remove duplicate sizing/fee math in `tantra-ui-core`, add pure `ResearchDossierViewModel` & `PayoffCurvePrimitive`, and render dossiers in `tantra-tui` / `tantra-cli`.
2. `tantra-ui-web`: Build all Research Tab **Atoms** (6), **Molecules** (7), and **Organisms** (5) per [`tantra-ui-web/docs/design/0003`](../../tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md); wire `WorkspaceBus` to `/api/v2/stream` so both in-process Copilot (migrated to `/api/v2/acp`) and external Claude/Gemini MCP runs auto-focus and populate the center **Research** tab; retire mock `WatchlistResearch.tsx` and migrate `portfolios-store.ts` / `portfolio-risk-math.ts` to runtime `/api/v2/portfolios`.

### Phase 5 — Golden E2E Verification & Documentation (`tantra-docs` `0007`)
1. Deterministic prompt-replay + golden `ResearchDossier` fixture suite verifying UC1 (`₹1,00,000`), UC2 (`₹10,000` accepted defined-risk spread vs refused high-drag/oversized lot), and UC3 (`₹10,000/mo × 24m` SIP + swing diversification over existing concentrated IT portfolio) identically across ACP and MCP transports.
2. Publish user and developer guides in `tantra-docs` (`mkdocs build --strict` green).
