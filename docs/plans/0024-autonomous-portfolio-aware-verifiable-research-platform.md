# Plan 0024: Autonomous, Portfolio-Aware, Verifiable Research & Trade Discovery Platform

**Status**: In Progress — **Phases 0, 1 & 2 complete** (`tantra-core` `0007`, `tantra-data` `0012`, `tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`, `tantra-exec` `0005`, `tantra-agent` `0022`, `tantra-runtime` `0014`); **Phase 4 Slice (`Options Lab` & `Futures Lab` Atomic Design suite in `tantra-ui-web`) shipped 2026-11-30**; Phases 3, remaining Phase 4, and Phase 5 open
**Date**: 2026-11-28 (Updated 2026-11-30)
**Target Scope**: Platform-wide (`tantra-core`, `tantra-ledger`, `tantra-risk`, `tantra-market`, `tantra-exec`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`, `tantra-ui-web`, `tantra-strategies`, `tantra-data`, `tantra-docs`)
**Architecture Design**: [`docs/design/0007-autonomous-verifiable-portfolio-aware-research-and-ui.md`](../design/0007-autonomous-verifiable-portfolio-aware-research-and-ui.md)

---

## 0. Executive Summary & Objective

Enable both **in-process LLMs** (`tantra-agent-acp` / `tantra-agent-llm`) and **external LLMs** (Claude Code/Desktop, Gemini CLI/Antigravity, Cursor, Zed over MCP) to autonomously execute a verifiable, portfolio-aware quantitative research loop and populate the workstation **Research** tab with auditable calculations, charts, suitability checks, Derivatives Lab (`Options Lab` & `Futures Lab`) positioning analytics, and risk-gated trade candidates across three canonical user journeys:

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
| **L2** | `tantra-market` | `0007` ✅ implemented (`b35712d`/`eca937b`; [index](../../tantra-market/docs/plans/README.md)) | `0017`, `0018` ✅ closed ([closed index](../../tantra-market/docs/gaps/README.md)); follow-ups [`0019`](../../tantra-market/docs/gaps/0019-mcx-agri-commodity-fee-class.md), [`0020`](../../tantra-market/docs/gaps/0020-options-intraday-oi-timeseries-and-futures-buildup-projections.md) | Canonical `FeeSchedulePort` adapter over `india::costs` (incl. MCX/CDS), multi-leg exact-`Decimal` option payoff/break-even/theta surface; follow-up `0020` for intraday OI timeseries & 50d futures cycle readers |
| **L2** | `tantra-exec` | `0005` ✅ implemented (`cebb4ba`/`5a2f242`; [index](../../tantra-exec/docs/plans/README.md)) | `0013` ✅ closed ([closed index](../../tantra-exec/docs/gaps/README.md)); follow-up `0014` (paper SPAN margin) | `PaperExchange::deposit_cash` for SIP schedules, `BrokerExecutor::estimate_basket_margin`, buy-hedge-first multi-leg spread sequencer |
| **L3A** | `tantra-agent` | `0022` ✅ implemented (`2026-11-30`, see [index](../../tantra-agent/docs/plans/README.md)) | `0022`, `0023` ✅ closed (see [index](../../tantra-agent/docs/gaps/README.md)); follow-ups `0024`–`0026` | Unified `ToolCatalog` across MCP & ACP, R4 dependency cleanup in `tantra-agent-mcp`, `calc.rs` sizing/fee dedup, 4 specialist `AgentSpec`s + `publish_research_dossier` |
| **L3B** | `tantra-runtime` | `0014` ✅ implemented (`2026-11-30`, see [index](../../tantra-runtime/docs/plans/README.md)) | `0040`, `0041`, `0042` ✅ closed ([index](../../tantra-runtime/docs/gaps/README.md)); follow-ups [`0043`](../../tantra-runtime/docs/gaps/0043-portfolio-store-and-chat-scoping-follow-ups.md), [`0044`](../../tantra-runtime/docs/gaps/0044-cashflow-backtest-follow-ups.md), [`0045`](../../tantra-runtime/docs/gaps/0045-mcp-endpoint-and-dossier-follow-ups.md), [`0046`](../../tantra-runtime/docs/gaps/0046-derivatives-lab-oi-timeseries-and-futures-cycle-endpoints.md) | Unify 3 portfolio worlds (`501` fix + SQLx SSOT), `/api/v2/mcp` + `/api/v2/research/dossiers` + `/api/v2/stream` WS push, `CashFlowSchedule` backtest engine; `0046` for `/options/oi-timeseries` & `/futures/buildup-cycle` |
| **L4** | `tantra-ffi` | [`0006`](../../tantra-ffi/docs/plans/0006-python-sdk-research-dossier-cashflow-and-mcp-client.md) | [`0012`](../../tantra-ffi/docs/gaps/0012-expose-cashflow-backtest-and-dossier-schemas-in-wheel.md) | Wheel schema codegen (`v12`), `tantra.client` portfolio/dossier/cashflow-backtest bindings, Python ACP/MCP helper |
| **L5A** | `tantra-ui` | [`0012`](../../tantra-ui/docs/plans/0012-research-dossier-core-view-models-and-tui-cli-parity.md) | [`0012`](../../tantra-ui/docs/gaps/0012-deduplicate-ui-core-sizing-fees-and-add-dossier-primitives.md) | Retire `tantra-ui-core` sizing/fee duplicates, add WASM-clean `ResearchDossierViewModel` & `PayoffCurvePrimitive`, TUI/CLI dossier rendering |
| **L5B** | `tantra-ui-web` | [`0019`](../../tantra-ui-web/docs/plans/0019-agent-populated-research-workbench-and-acp-unification.md) (Slice 3A ✅) + Design [`0003`](../../tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md) | [`0088`](../../tantra-ui-web/docs/gaps/0088-research-tab-dossier-workbench-and-atomic-components.md) (Derivatives Lab ✅), [`0089`](../../tantra-ui-web/docs/gaps/0089-workspace-bus-dossier-stream-and-acp-displayblock-bridge.md), [`0090`](../../tantra-ui-web/docs/gaps/0090-retire-mock-watchlist-research-and-ts-portfolio-risk-duplication.md) | Shipped `Options Lab` & `Futures Lab` (6 Atoms, 8 Molecules, 2 Dual-Mount Organisms); remaining Research Dossier suite, `WorkspaceBus` `/api/v2/stream` hydration, `AgentPane` → ACP migration, retire `WatchlistResearch.tsx` & TS risk math |
| **L6** | `tantra-strategies` | [`0007`](../../tantra-strategies/docs/plans/0007-lump-sum-options-defined-risk-and-sip-swing-strategy-packs.md) | [`0019`](../../tantra-strategies/docs/gaps/0019-portfolio-aware-sip-swing-and-small-cap-options-templates.md) | Runnable verifiable strategy manifests for UC1 (`qvm_diversified_lumpsum`), UC2 (`defined_risk_vertical_spread`), UC3 (`monthly_sip_swing_core_satellite`), sizing dedup |
| **L6** | `tantra-data` | `0012` ✅ implemented (`e2a8465`; [index](../../tantra-data/docs/plans/README.md)) | `0035` ✅ closed ([closed index](../../tantra-data/docs/gaps/README.md)); follow-ups [`0036`](../../tantra-data/docs/gaps/0036-fno-tick-size-and-freeze-qty-sources.md), [`0037`](../../tantra-data/docs/gaps/0037-intraday-chain-timeseries-and-rolling-futures-oi-cycle-projections.md) | NSE F&O bhavcopy contract master + lot sizes + index OHLCV (`NIFTY 50`, `INDIA VIX`) + sector/ETF projections; `0037` for continuous 50d futures OI & intraday chain CAS |
| **L6** | `tantra-docs` | [`0007`](../../tantra-docs/docs/plans/0007-autonomous-research-use-cases-and-mcp-acp-guides.md) | [`0007`](../../tantra-docs/docs/gaps/0007-document-verifiable-research-workflows-and-external-mcp-ui-sync.md) | End-to-end guides for UC1–UC3 across in-process Copilot, Claude Code/Desktop, and Gemini CLI |

---

## 2. Bottoms-Up Implementation Phases & Dependencies

### Phase 0 — L0 Kernel Contracts & Data Foundations (`tantra-core` `0007`, `tantra-data` `0012`)
1. Land `ResearchDossier`, `UseCaseKind`, `VerificationReceipt`, `PortfolioImpactDelta`, `SuitabilityVerdict`, `CashFlowSchedule`, `OptionsCapitalCheck`, and `FeeSchedulePort` in `tantra-core` (`SCHEMA_VERSION` bump with frozen compatibility snapshot and `wasm32-unknown-unknown` check). **Done 2026-11-28** — `tantra-core` `f09f7ef`, `SCHEMA_VERSION` v12.
2. Land NSE F&O contract master + lot sizes + index bars + sector/ETF bridge projections in `tantra-data` so UC2 (`options_chain` / `fo_contracts`) and UC1/UC3 (`Sector` diversification) operate over real pinned Lakehouse v3 commits. **Done 2026-11-28** — `tantra-data` `e2a8465`/`07d148e` (`reference/instruments` NFO + indices, `market/bars` NFO/INDEX, `derivatives/open_interest`, `reference/classifications`), Rust `ClassificationsProjectionReader` `tantra-market` `5fb22ae`.

### Phase 1 — L1/L2 Domain Math, Suitability Gates & Fee/Sizing De-Duplication (`tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`, `tantra-exec` `0005`)
1. `tantra-ledger`: Add `Constraint::GroupBounds` (sector/asset caps), `compute_concentration_delta` (before/after HHI, $N_{\text{eff}}$, pairwise correlation, marginal Euler risk share), `multi_period_cashflow_optimize` (periodic deposits + `allocate_discrete` + carry-forward cash), and exact-`Decimal` `xirr` in `tantra-ledger-performance`. Deduplicate `mpo.rs::ordered_bounds`. **Done 2026-11-28** — `tantra-ledger` `ebe0c4f`, `95e7f15`, `fe0d650`.
2. `tantra-market`: Expose canonical `FeeSchedulePort` over `india::costs` + multi-leg exact-`Decimal` option payoff/break-even/theta surface (`tantra-market-pricing` + `tantra-market-finance`). **Done 2026-11-28 / 2026-11-30** — `tantra-market` `b35712d`, `eca937b`, `b582ae5` (MCX/CDS).
3. `tantra-risk`: Add `OptionsSuitabilityGate` (lot cost vs capital, spread vs naked margin, round-trip fee-drag bps cap, break-even vs IV move) and `PortfolioConcentrationGate` (single-scrip & sector accumulation breach refusal). **Done 2026-11-28** — `tantra-risk` `86f765d`, `191ee34`.
4. `tantra-exec`: Add `PaperExchange::deposit_cash` for SIP backtests, `BrokerExecutor::estimate_basket_margin`, and buy-hedge-first multi-leg spread ordering. **Done 2026-11-28** — `tantra-exec` `cebb4ba`, `5a2f242`.

### Phase 2 — L3 Unified Portfolio SSOT, Cash-Flow Backtest & Unified MCP/ACP Dossier Hub (`tantra-agent` `0022`, `tantra-runtime` `0014`)
1. `tantra-runtime`: SQLx-persisted, `Caller`-scoped `PortfolioRepository` + `/portfolio` valuation + `/api/v2/portfolios/{id}/{risk,impact}` + `CallerPortfolioReader`. **Done 2026-11-29** (closed gap `0040`; follow-ups in `0043`).
2. `tantra-runtime-backtest`: `BacktestEngine::with_cashflow_schedule`, `Strategy::on_cashflow`, `SipRebalancer`, `xirr`/`twrr`/`total_contributed`, comma-separated universes. **Done 2026-11-29** (closed gap `0042`; follow-ups in `0044`).
3. `tantra-agent` + `tantra-runtime`: Unified `ToolCatalog`, R4 dependency cleanup, `calc.rs` sizing/fee dedup, 4 specialist `AgentSpec`s, `publish_research_dossier`, `ResearchDossierRepository` + `/api/v2/research/dossiers` + `/api/v2/stream` `research` channel + caller-scoped `/api/v2/mcp`. **Done 2026-11-30** (closed gaps `tantra-agent` `0022`/`0023` & `tantra-runtime` `0041`; follow-ups in `tantra-runtime` `0045`–`0046`).

### Phase 3 — L4/L6 Python Wheel & Runnable Strategy Packs (`tantra-ffi` `0006`, `tantra-strategies` `0007`)
1. Regenerate `tantra-ffi` schemas & Python bindings for `ResearchDossier`, `CashFlowSchedule`, `/portfolios`, and `/research/dossiers`.
2. Ship runnable, tested `tantra-strategies` manifests for UC1 (`qvm_diversified_lumpsum`), UC2 (`defined_risk_vertical_spread` + `liquid_index_etf_fallback`), and UC3 (`monthly_sip_swing_core_satellite`), retiring `tantra_strategies/strategies/sizing.py` duplicates.

### Phase 4 — L5 UI Atomic Components, Derivatives Labs, Live Research Tab Hydration & De-Duplication (`tantra-ui` `0012`, `tantra-ui-web` `0019`)
1. `tantra-ui`: Remove duplicate sizing/fee math in `tantra-ui-core`, add pure `ResearchDossierViewModel` & `PayoffCurvePrimitive`, and render dossiers in `tantra-tui` / `tantra-cli`.
2. `tantra-ui-web` (**Slice 3A Done 2026-11-30**): Shipped StockMojo-inspired **`Options Lab`** (`OptionsLabWorkbench`) and **`Futures Lab`** (`FuturesLabWorkbench`) dual-mount organisms + 6 Derivatives Atoms + 8 Derivatives Molecules + pure-`Decimal` `options-lab.ts` & `futures-lab.ts` engines (`185` passing unit tests). Remaining: Research Dossier Atoms (6), Molecules (7), and Organisms (5) per [`tantra-ui-web/docs/design/0003`](../../tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md) §2.1–2.3; wire `WorkspaceBus` to `/api/v2/stream` + migrate `AgentPane` to `/api/v2/acp` (`gap 0089`); retire `WatchlistResearch.tsx` and migrate `portfolios-store.ts` / `portfolio-risk-math.ts` to runtime `/api/v2/portfolios` (`gap 0090`).

### Phase 5 — Golden E2E Verification & Documentation (`tantra-docs` `0007`)
1. Deterministic prompt-replay + golden `ResearchDossier` fixture suite verifying UC1 (`₹1,00,000`), UC2 (`₹10,000` accepted defined-risk spread vs refused high-drag/oversized lot), and UC3 (`₹10,000/mo × 24m` SIP + swing diversification over existing concentrated IT portfolio) identically across ACP and MCP transports.
2. Publish user and developer guides in `tantra-docs` (`mkdocs build --strict` green).
