# 0007 — Autonomous, Verifiable, Portfolio-Aware Research & Live UI Workbench Across L0–L6

**Status**: In Implementation — Phases 0–2 (L0–L3 Rust contracts, domain gates, portfolio SSOT, cash-flow backtest & `/api/v2/mcp` + dossier store) & L5B Derivatives Lab UI (`Options Lab` & `Futures Lab` dual-mount suite) **LANDED**; Phases 3–5 in progress
**Date**: 2026-11-28 (Updated 2026-11-30)
**Extends**: [`0004-data-catalog-lakehouse-layout.md`](0004-data-catalog-lakehouse-layout.md), [`0005-agent-orchestration-over-acp.md`](0005-agent-orchestration-over-acp.md), [`0006-runtime-api-surface.md`](0006-runtime-api-surface.md)
**Master Plan**: [`docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`](../plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md)

---

## 1. Problem Statement & Canonical User Journeys

Today, `tantra` possesses rich quantitative, market, risk, ledger, backtest, MCP, ACP, and Dockview UI building blocks, **but research and trade discovery remain manual and fragmented**:
- Users manually click through Screener, Option Chain, Strategy Tester, Portfolio Risk, and Experimental Analysis tabs.
- When an LLM is invoked—either **in-process** (`tantra-agent-chat` / `tantra-agent-acp` backed by configured `tantra.jsonc` providers) or **externally** (Claude Code/Desktop, Gemini CLI/Antigravity, Cursor, Zed over MCP)—it cannot execute a closed-loop, portfolio-aware quant workflow end-to-end and populate the workstation **Research** tab with cryptographically/reproducibly verified calculations.

This design establishes a single architecture across **Tiers L0–L6** that solves three canonical wealth, derivatives, and systematic-savings journeys end-to-end:

| ID | User Prompt Archetype | Core Financial & Engineering Problem | Required Verifiable Output in Research Tab |
|---|---|---|---|
| **UC1** | *"I have 1 lakh (₹1,00,000), find me a good place to invest."* | Lump-sum capital allocation conditioned on existing holdings, regime, QVM/fundamental quality, liquidity (`ADV20`), whole-share discrete sizing, statutory delivery charges, and walk-forward validation. | **Capital Deployment Dossier**: Existing portfolio audit, regime banner, screened candidates, walk-forward/signal-study receipts, discrete whole-share basket (`<= ₹1,00,000` incl. fees), before/after HHI & sector/correlation delta, and risk-gated `TradePlan` staging. |
| **UC2** | *"I have ₹10,000 — is that a good Options trade I can take?"* | Small-capital derivatives suitability & feasibility: NSE lot-size × premium vs ₹10,000 cap, SPAN+exposure margin for spreads/shorts, round-trip statutory + flat brokerage drag (`₹40` on `₹10,000` = `40 bps` capital drag, often `3–8%` of option premium), theta decay, break-even vs IV `1σ` move, and SEBI/risk refusal when unviable. | **Options Feasibility & Trade Dossier**: Lot-cost & margin gate table, round-trip `FeeBreakdown` drag meter, exact-`Decimal` payoff + Greeks + break-even chart, `OptionsLabWorkbench` OI/GEX/Theta/IV positioning cards, historical IV/move study, and **either** a verified defined-risk trade **or** an explicit `SuitabilityVerdict::Refused` with mathematical proof and capital-appropriate alternatives. |
| **UC3** | *"Expecting ₹10,000 monthly savings for 2 yrs, find me swing / better diversified trade."* | Multi-period recurring cash-flow (`24 × ₹10,000` IST schedule = `₹2,40,000` cumulative inflow) combining core diversification (anti-accumulation against existing holdings) with a systematic swing sleeve, carry-forward cash, 24× transaction friction, `XIRR` (`MWRR`) vs `TWRR`, and drawdown stress. | **Recurring Savings & Swing Diversification Dossier**: 24-month `CashFlowSchedule` simulator, core-vs-swing sleeve split (with `FuturesLabWorkbench` 50-day buildup regime context), historical cash-flow backtest + block-bootstrap fan chart (`XIRR`, `TWRR`, max DD, cash drag), existing-portfolio de-concentration proof (HHI, effective-$N$, Euler risk share), and monthly execution playbook. |

---

## 2. Seven Root Architectural Gaps Discovered in Codebase Audit

1. **Three Disconnected Portfolio Worlds ([root gap 0030](../gaps/0030-portfolio-state-fragmentation-across-ui-runtime-ledger.md))**:
   - `tantra-ui-web/src/lib/portfolios-store.ts` keeps user holdings/transactions in browser `localStorage` (`tantra.portfolios.v1`) synced as an opaque JSON blob inside `Profile`, computing HHI / Euler risk in TypeScript (`portfolio-risk-math.ts`).
   - `tantra-runtime-api-rest/src/portfolio.rs` previously returned **`501 not_implemented`** on `GET /portfolio`, `/accounts`, `/positions`, `/holdings` (resolved on runtime side in closed gap `0040`; UI client cutover tracked in `tantra-ui-web` gap `0090`).
   - `tantra-agent-chat-tools` (`portfolio_view`) queried `SharedLedger` (`LedgerPortfolioReader`), which only saw OMS `rest-api` fills—never the user's held equity/ETF/MF portfolio (resolved via `CallerPortfolioReader` in `tantra-runtime` closed gap `0040`).
2. **Split-Brain Tool Surface Between External MCP & In-Process Chat ([root gap 0031](../gaps/0031-mcp-chat-tool-split-and-external-agent-ui-blindness.md))**:
   - `McpServer` (`tantra-agent-mcp/src/server.rs`) originally exposed 28 quant/job/library tools without portfolio, screener, quote, option-chain, or fundamental tools, while `tantra-agent-chat-tools` lacked the MCP quant/validation engines (`tantra-agent` plan `0022` unified `ToolCatalog` + runtime `/api/v2/mcp`; remaining wiring follow-ups tracked in `tantra-runtime` gap `0045`).
3. **External MCP Isolation & Dropped `DisplayBlock`s in Web UI ([root gap 0031](../gaps/0031-mcp-chat-tool-split-and-external-agent-ui-blindness.md))**:
   - `AgentPane.tsx` still speaks bespoke `/api/chat` (`/ws/chat`) instead of ACP (`/api/v2/acp`), extracts only `OverlayScene` and `CodeDiff`, and **drops `DisplayBlock::{View, Table, MetricGrid, Chart, Alert}`**. `WorkspaceBus` live `/api/v2/stream` `research` subscription is tracked in `tantra-ui-web` gap `0089`.
4. **Closed-Book-Only Optimization & Backtesting ([root gap 0032](../gaps/0032-missing-cashflow-sip-simulation-and-options-capital-suitability.md))**:
   - Resolved across `tantra-ledger` plan `0007` (`Constraint::GroupBounds`, `ConcentrationDelta`, `multi_period_cashflow_optimize`, `xirr`), `tantra-exec` plan `0005` (`PaperExchange::deposit_cash`), and `tantra-runtime` closed gap `0042` (`BacktestEngine::with_cashflow_schedule`, `SipRebalancer`; follow-ups in `tantra-runtime` gap `0044`).
5. **Missing Small-Capital Options Suitability & Lot/Fee-Drag Gate ([root gap 0032](../gaps/0032-missing-cashflow-sip-simulation-and-options-capital-suitability.md))**:
   - Resolved in `tantra-risk` plan `0004` (`OptionsSuitabilityGate`, `PortfolioConcentrationGate`), `tantra-market` plan `0007` (`IndiaFeeSchedule` + `evaluate_option_structure`), and `tantra-data` plan `0012` (NSE F&O contract/lot master; tick/freeze & continuous OI timeseries follow-ups in `tantra-data` gaps `0036`–`0037`, `tantra-market` gap `0020`, `tantra-runtime` gap `0046`).
6. **Canonical Verifiable `ResearchDossier` Wire Contract**:
   - Landed in `tantra-core` plan `0007` (`SCHEMA_VERSION` v12: `ResearchDossier`, `VerificationReceipt`, `PortfolioImpactDelta`, `SuitabilityVerdict`, `CashFlowSchedule`, `OptionsCapitalCheck`, `FeeSchedulePort`) and `tantra-runtime` closed gap `0041` (`ResearchDossierRepository` + `/api/v2/research/dossiers` + `/api/v2/stream` `research` channel).
7. **Research Tab & Derivatives Lab Atomic Design (`ExperimentalAnalysisTab.tsx`)**:
   - Dual-mount `Options Lab` (`OptionsLabWorkbench`) and `Futures Lab` (`FuturesLabWorkbench`) organisms + 6 Atoms + 8 Molecules landed in `tantra-ui-web` (`2026-11-30`); `ResearchWorkbenchHost` and UC1–UC3 `ResearchDossier` organisms remain tracked in `tantra-ui-web` gap `0088`.

---

## 3. Target End-to-End Architecture (Dual-Mode LLM Parity Across L0–L6)

```mermaid
flowchart TB
    subgraph Clients["LLM & Workstation Clients"]
        ExtLLM["External LLMs\n(Claude Code/Desktop, Gemini CLI,\nCursor, Zed via MCP)"]
        InProcUI["tantra-ui-web (Dockview)\nResearch Tab + Options/Futures Labs + Copilot"]
        TuiCli["tantra-tui / tantra-cli\n(Ratatui + `tantra ask`)"]
    end

    subgraph L3B["L3B House — tantra-runtime (`tantra serve`)"]
        McpHttp["POST/GET /api/v2/mcp\n(Authenticated Streamable-HTTP/SSE\n+ thin stdio proxy)"]
        AcpWs["GET /api/v2/acp\n(ACP JSON-RPC over WS)"]
        DossierApi["GET/POST /api/v2/research/dossiers\n+ /api/v2/stream (`research_dossier` event)"]
        PortfolioApi["GET/PUT /api/v2/portfolios\n+ /portfolio/impact (Caller-scoped SSOT)"]
        BacktestSvc["tantra-runtime-backtest\n(Lump-Sum + CashFlowSchedule SIP + Walk-Forward)"]
    end

    subgraph L3A["L3A Agent — tantra-agent"]
        Catalog["Unified `ToolCatalog` + 2-Tier Gateway\n(`tantra_search_tools` / `tantra_describe_tool`)"]
        Orchestrator["Autonomous Research Workflow\n(`AgentSpec` Specialists: Auditor, Allocator,\nOptions Suitability, SIP/Swing Planner)"]
        Verifier["Dossier Provenance Verifier\n(Binds `VerificationReceipt` SHA-256 + `RunId`s)"]
    end

    subgraph L1_L2["L1–L2 Domain & Market Engines (Pure Decimal, Zero-Floats)"]
        Risk["L1 `tantra-risk`\n`RiskEngine` + `OptionsSuitabilityGate`\n+ `ConcentrationGate` (Fail-Closed)"]
        Ledger["L1 `tantra-ledger`\nFIFO Lots + `GroupBounds` + `CashFlowMpo`\n+ `ConcentrationDelta` + `XIRR`"]
        Market["L2 `tantra-market`\n`CostSchedule` + `MarginModel` + Chain/Payoff\n+ Lakehouse `ManifestResolver`"]
        Exec["L2 `tantra-exec`\n`PaperExchange` Cashflow + Basket Margin\n+ Hedged Spread Sequencer"]
    end

    subgraph L0["L0 Kernel — tantra-core"]
        Contracts["`ResearchDossier` · `VerificationReceipt` · `PortfolioImpactDelta`\n`CashFlowSchedule` · `OptionsFeasibility` · `TradePlan` · `Decision`"]
    end

    ExtLLM <-->|"MCP JSON-RPC (Caller Token)"| McpHttp
    InProcUI <-->|"ACP JSON-RPC"| AcpWs
    TuiCli <-->|"ACP JSON-RPC"| AcpWs
    InProcUI <-->|"Live WS Push + REST"| DossierApi
    TuiCli <-->|"Live WS Push + REST"| DossierApi

    McpHttp --> Catalog
    AcpWs --> Orchestrator
    Orchestrator --> Catalog
    Catalog --> Verifier
    Verifier --> DossierApi
    Catalog --> PortfolioApi
    Catalog --> BacktestSvc
    BacktestSvc --> Ledger
    BacktestSvc --> Market
    BacktestSvc --> Exec
    Catalog --> Risk
    Risk --> Contracts
    Ledger --> Contracts
    Market --> Contracts
```

### 3.1 Dual-Mode LLM Symmetry (In-Process vs External Claude/Gemini)
1. **One `ToolCatalog`, Two Transports**:
   - Every read, quant, simulation, suitability, and dossier-publishing tool implements a single transport-agnostic trait in `tantra-agent-core` (`UnifiedTool`), carrying `ToolRiskHint` (`readOnlyHint`, `destructiveHint`, `idempotentHint`) from `tantra-risk`.
   - **In-Process LLMs** (`OpenAiCompatibleProvider`, OmniRoute, Anthropic/Gemini API keys, or local GGUF in `tantra-agent-llm`) run inside `tantra-agent-acp::AgentHost` mounted at `/api/v2/acp`, using `AgentSpec` inline/sub-session delegation ([`design/0005`](0005-agent-orchestration-over-acp.md)) and the two-tier discovery tools (`tantra_search_tools`, `tantra_describe_tool`) so prompt token budgets stay compact even across 65+ tools.
   - **External LLMs** (Claude Desktop/Code, Gemini CLI, Cursor, Zed) connect either **directly** to authenticated `POST/GET /api/v2/mcp` (Streamable-HTTP/SSE on `tantra-runtime`) or via `mcp_stdio_server --runtime-url http://127.0.0.1:8080` acting as a thin authenticated bridge.
2. **Shared Runtime State & Live Research Tab Hydration**:
   - Because both `/api/v2/acp` and `/api/v2/mcp` execute against the same `Caller`-scoped `AppState` inside `tantra-runtime`:
     - Both read the exact same `Caller` portfolio (`PortfolioValuationService` unifying user holdings + OMS `SharedLedger` open positions/orders).
     - Both execute backtests/sweeps against the same pinned Lakehouse v3 commit (`ManifestResolver`).
     - When **either** an in-process agent or external Claude/Gemini invokes `publish_research_dossier` (or `present_view`), `tantra-runtime` validates every `VerificationReceipt` ID against `RunStore` / `DataReferenceStore` / `ManifestResolver`, persists the `ResearchDossier` in SQLite/Postgres (`research_dossiers` table), and broadcasts `StreamEvent::ResearchDossierUpdated` on `/api/v2/stream`.
     - `tantra-ui-web` (`WorkspaceBus`) and `tantra-tui` (`PaneStack`) immediately focus/badge the center **Research** tab and render the complete interactive dossier!

---

## 4. Autonomous Thought Process & Verifiable Tool Protocol

No LLM prose number is ever trusted directly (`.agents/rules/security-and-secrets.md` — **Untrusted AI Principle**). Every research workflow follows a deterministic **7-Stage Verifiable Thought Protocol** enforced by system skill prompts (`tantra-agent-prompt`) and structurally validated by `publish_research_dossier`:

1. **Stage 1 — Intent & Constraint Classification**:
   - Parse capital mode (`LumpSum(Money)` | `OptionsCheck { budget: Money, underlying_hint }` | `RecurringCashFlow(CashFlowSchedule)`), horizon, product permissions, and user risk profile.
2. **Stage 2 — Caller Portfolio & Concentration Baseline (`portfolio_audit`)**:
   - Call `portfolio_view` + `portfolio_risk_snapshot` for the authenticated `Caller`.
   - Compute baseline total equity, free cash, single-name weights, sector weights, HHI ($\sum w_i^2$), effective holdings ($N_{\text{eff}} = 1 / \text{HHI}$), pairwise return correlations, and Euler variance risk shares.
   - If the user has no holdings yet, record an explicit `PortfolioBaseline::EmptyCashOnly` state—never invent holdings.
3. **Stage 3 — Dynamic Tool & Strategy Discovery (`tantra_search_tools` + `tantra_library_search`)**:
   - Query the MCP gateway for domain-appropriate screeners, pricing models, optimizers, and runnable `tantra-strategies` manifests (`manifests/strategies/registry.json`).
4. **Stage 4 — Candidate Universe Screening & Anti-Accumulation Filtering**:
   - Run `screener_scan` / `fund_search` / `fo_contracts` + `options_chain` at an explicit `as_of` snapshot.
   - Automatically penalize or exclude candidates whose symbol/underlying or over-indexed sector is already above the caller's `RiskBudget` concentration cap (**preventing single-point accumulation** unless the user explicitly requested adding to a winner within bounds).
5. **Stage 5 — Exact-`Decimal` Simulation, Pricing & Friction Accounting**:
   - **UC1 (₹1,00,000 Lump Sum)**: Run `tantra_portfolio_optimize` (`Hrp` / `RiskParity` / `MeanVariance` with `Constraint::GroupBounds` over held + candidate assets) → `allocate_discrete` for whole NSE shares within ₹1,00,000 net of `CostSchedule` delivery fees → `run_backtest` + `tantra_walk_forward` (`IS/OOS`, `WFE`, `DSR`, `ValidationBlock` 6-gate audit).
   - **UC2 (₹10,000 Options Check)**: Run `options_feasibility_check` (`tantra-risk` + `tantra-market-finance`):
     - Compute `min_lot_premium = lot_size × ask_price` (long leg) or `MarginModel` SPAN+exposure (spread/short).
     - Compute round-trip `FeeBreakdown` (`₹20 × 2 × legs` brokerage + Finance Act 2026 `0.15%` option STT on sell + exchange turnover + SEBI + stamp duty + `18%` GST) and `fee_drag_bps = total_fees / capital`.
     - Compute exact-`Decimal` payoff grid, Greeks (`tantra_price_derivatives`), theta/day % of ₹10,000, and break-even move % vs ATM IV expected move ($\sigma_{\text{IV}} \sqrt{T/365}$).
     - Run `strategy_loop_eval` / historical option-move study. If `min_lot_premium > ₹10,000`, naked short margin > `₹10,000`, `fee_drag_bps > max_fee_drag_bps`, or probability-of-profit after fees fails suitability, emit `SuitabilityVerdict::Refused` with exact math and suggest defined-risk / liquid ETF alternatives that *do* pass.
   - **UC3 (₹10,000/mo × 24m SIP + Swing Diversification)**: Construct `CashFlowSchedule::monthly(Money::inr(10_000), 24, start_date_ist)` → run `multi_period_cashflow_optimize` (core diversified ETFs/equities complementing existing portfolio + bounded swing sleeve from `qullamaggie` / `alpha30_factor` / `supertrend_swing` manifests) → execute `run_cashflow_backtest` + `tantra_monte_carlo` block bootstrap → compute `XIRR` (`MWRR`), `TWRR`, carry-forward residual cash, 24-installment statutory fee total, and before/after diversification improvement ($\Delta \text{HHI} < 0$, $\Delta N_{\text{eff}} > 0$).
6. **Stage 6 — Hard Provenance & Risk Gate Verification**:
   - `publish_research_dossier` rejects any payload whose metric claims lack a matching server-side `VerificationReceipt` (`run_id`, `ref_id`, `lakehouse_commit_sha`, `fee_schedule_id`, `audit_hash`).
   - Any actionable order candidate is converted into a `TradePlan` / `Decision` and pre-checked via `RiskEngine::check_trade_plan` + `ConcentrationGate` + `OptionsSuitabilityGate` (`ReadOnly` simulation; zero orders placed without explicit user approval in `OrderPanelDock` / `ApprovalQueue`).
7. **Stage 7 — Live Research Tab Rendering**:
   - Runtime stores and streams `ResearchDossier` (`v12` wire contract) to `tantra-ui-web` (`ResearchDossierWorkbench` inside Dockview `"analysis"` center panel) and `tantra-tui`.

---

## 5. Atomic Design Inventory for the Research Tab & Derivatives Labs (`tantra-ui-web` & `tantra-ui-core`)

Full component props and state specification live in [`tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md`](../../tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md). Summary of UI building blocks:

### 5.1 Research Dossier Atoms (`src/components/atoms/research/` — Planned)
- `VerificationSealBadge`: Cryptographic provenance pill (`Verified · Run #… · Commit sha256:…` | `Unavailable` | `Refused`) opening receipt details on click.
- `SuitabilityVerdictPill`: Semantic status badge (`Suitable`, `Conditional — High Fee Drag`, `Refused — Capital / Lot / Margin Breach`).
- `DeltaMetricChip`: Before → After numeric comparison chip (`HHI 0.38 → 0.16`, `N_eff 2.6 → 6.2`, `Sector IT 62% → 34%`) using `decimal.js` formatting only.
- `FeeDragMeter`: Horizontal stacked bar showing statutory STT, brokerage, exchange/SEBI/stamp/GST bps vs expected edge.
- `ValidationGateRow`: Six-gate statistical audit indicator (`DSR`, `PBO`, `WFE`, `Holdout`, `Bootstrap`, `CostStress` from `tantra_core::analytics::ValidationBlock`).
- `UseCaseModeTag`: Pill identifying dossier archetype (`₹1L Lump-Sum`, `₹10k Options Check`, `₹10k/mo × 24m SIP + Swing`).

### 5.2 Research Dossier Molecules (`src/components/molecules/research/` — Planned)
- `AgentThoughtTimelineBar`: Compact live progress strip inside the Research tab showing active MCP/ACP tool steps (`1. Portfolio Audit ✓ → 2. Screen ✓ → 3. Walk-Forward ✓ → 4. Risk Gate ✓`).
- `PortfolioBeforeAfterCard`: Side-by-side holdings/sector/asset-class allocation bars, HHI, $N_{\text{eff}}$, max single-stock weight, and single-point accumulation warnings.
- `CandidateTradeCard`: Ranked trade/investment card with discrete whole-share qty, entry/SL/target (`TradePlan`), `FeeBreakdown`, 6-gate badge row, correlation to existing portfolio, and `"Stage in Order Ticket"` CTA.
- `OptionsFeasibilityCard`: Lot size × ask vs budget check, SPAN+exposure margin box, round-trip ₹40+statutory fee drag %, theta/day bleed, and break-even vs `1σ` IV move comparison.
- `PayoffBreakEvenChart`: Exact-`Decimal` SVG/Canvas multi-leg option payoff at expiry + `T+n` curve with break-even markers, max-profit/max-loss callouts, and ±1σ IV cone.
- `SipCashflowTimelineCard`: Interactive 24-month contribution & rebalance table/chart (`Cumulative Invested ₹2,40,000`, `Simulated Ending Value`, `XIRR`, `TWRR`, carry-forward residual cash, core vs swing sleeve weights).
- `ProvenanceReceiptDrawer`: Slide-over inspector displaying `VerificationReceipt` (`lakehouse_commit_sha`, `as_of_ist`, `backtest_run_id`, `tool_call_audit_hashes`, `fee_schedule_version`, `"Re-verify Run"` button).

### 5.3 Research Dossier Organisms (`src/components/organisms/research/` — Planned)
- `ResearchWorkbenchHost`: Top-level container mounted by Dockview `"analysis"` (`Research` tab), switching cleanly between **AI Research Dossiers** (live-streamed from in-process Copilot or external Claude/Gemini MCP, with dossier history switcher) and **Manual Statistical Studies** (refactored `ExperimentalAnalysisTab`).
- `CapitalDeploymentDossierView` (**UC1**): Portfolio baseline + screened QVM/regime candidates + discrete ₹1,00,000 allocation basket + walk-forward equity/drawdown curve + before/after diversification proof.
- `OptionsSuitabilityDossierView` (**UC2**): Capital/lot/margin gate verdict + `PayoffBreakEvenChart` + fee-drag stress table + historical underlying move distribution + defined-risk spread / ETF fallback cards.
- `RecurringSavingsDossierView` (**UC3**): 24-month `CashFlowSchedule` fan chart + `XIRR` vs benchmark comparison + core-diversifier vs swing-rotation sleeve breakdown + monthly execution calendar.
- `SharedConcentrationAttributionPanel`: Reusable organism shared between `PortfolioRiskTab` and `ResearchWorkbenchHost` rendering correlation heatmap + marginal Euler variance contribution before/after proposed trades.

### 5.4 Derivatives Lab Suite — `Options Lab` & `Futures Lab` (`src/components/{atoms,molecules,organisms}/derivatives/` — **SHIPPED 2026-11-30**)
- **6 Atoms**: `BuildupPhaseBadge`, `PcrSentimentGauge`, `DualOiDivergenceBar`, `GexPolarityChip`, `CycleStreakStrip`, `IvRankThermometer`.
- **8 Molecules**: `PeCeDiffAndMultiStrikeChart`, `GammaExposureBarChart`, `SmartOiZoneCard`, `StraddleAndDecayCard`, `IvSkewAndGridCard`, `OptionTriggersTable`, `FuturesHeatmapGrid`, `FuturesCycleScannerTable`.
- **2 Dual-Mount Organisms**: `OptionsLabWorkbench` (Dockview `"options-lab"` + embedded Research study `15`) and `FuturesLabWorkbench` (Dockview `"futures-lab"` + embedded Research study `16`), backed by pure-`Decimal` `options-lab.ts` and `futures-lab.ts` engines and upstream provider gaps `tantra-data` `0037`, `tantra-market` `0020`, `tantra-runtime` `0046`.

---

## 6. Cross-Workspace De-Duplication & Refactoring Matrix

| Duplicate / Monolith Surface | Current Fragmented Locations | Canonical Target Owner | Action Tracked In |
|---|---|---|---|
| **Position Sizing Math (4×)** | `tantra-core::sizing`, `tantra-agent-chat-tools/src/calc.rs`, `tantra-ui-core`, `tantra-strategies/strategies/sizing.py` | **L0 `tantra-core::sizing`** + **L1 `tantra-risk::sizing_gate`** | `tantra-agent` closed gap `0022`, `tantra-ui` gap `0012`, `tantra-strategies` gap `0011`/`0019` |
| **Indian Statutory Costs (4×)** | `tantra-market-finance::india::costs` (canonical), `tantra-agent-chat-tools/src/calc.rs`, `tantra-ui-core`, `tantra-ui-web/src/lib/indian-charges.ts` | **L0 `FeeSchedulePort`** implemented once by **L2 `tantra-market-finance::india::costs`**, served via runtime/WASM | `tantra-core` closed gap `0012`, `tantra-market` closed gap `0017`, `tantra-agent` closed gap `0022`, `tantra-ui` gap `0012`, `tantra-ui-web` gap `0090` |
| **Portfolio Stores (3×)** | `tantra-ui-web` `portfolios-store.ts` (`localStorage`), `tantra-runtime` `portfolio_store.rs` (resolved in `0040`), `SharedLedger` (`LedgerPortfolioReader`) | **L3B `tantra-runtime` SQLx-backed `PortfolioService`** + **L1 `tantra-ledger-portfolio`** valuation | Root gap `0030`, `tantra-runtime` closed gap `0040` (follow-up `0043`), `tantra-ui-web` gap `0090` |
| **Portfolio Risk, HHI & Euler Attribution (2×)** | `tantra-ui-web/src/lib/portfolio-risk-math.ts` + `/api/portfolio-risk` (TypeScript) vs `tantra-core::quant` + `tantra-ledger-allocation` | **L1 `tantra-ledger-allocation::concentration`** + **L0 `tantra-core::quant`**, exposed via `/api/v2/portfolios/{id}/risk` | `tantra-ledger` closed gap `0023`, `tantra-runtime` closed gap `0040`, `tantra-ui-web` gap `0090` |
| **MPO Bounds Setup (2×)** | `tantra-ledger-allocation/src/mpo.rs::ordered_bounds` vs `src/lib.rs::prepare_input` | Single shared `prepare_constraints` helper in `tantra-ledger-allocation` | `tantra-ledger` closed gap `0024` ✅ |
| **MCP vs Chat Tool Registration (2×)** | `tantra-agent-mcp/src/{tools,server}.rs` vs `tantra-agent-chat-tools` | Unified **`ToolCatalog`** in `tantra-agent-core` + port adapters in `tantra-runtime` | Root gap `0031`, `tantra-agent` closed gap `0022`, `tantra-runtime` closed gap `0041` (follow-up `0045`) |
| **Chat WebSocket vs ACP Protocol (2×)** | Bespoke `/ws/chat` + `/api/chat` in `AgentPane.tsx` vs canonical `/api/v2/acp` (`tantra-agent-acp`) | **`GET /api/v2/acp`** everywhere (`tantra-tui`, `tantra-cli`, `tantra-ui-web`, `tantra-ffi`) | `tantra-agent` plan `0019` + closed gap `0022`, `tantra-ui-web` gap `0089` |
| **Hardcoded Float Mock Organism** | `tantra-ui-web/src/components/organisms/WatchlistResearch.tsx` (690 lines of `CRYPTO:BTCUSDT`/`NASDAQ:NVDA` float mocks) | **Delete/retire** in favor of live watchlist & `ResearchWorkbenchHost` components | `tantra-ui-web` gap `0090` (closes root gap `0012` violation) |
| **1,266-Line `ExperimentalAnalysisTab` Monolith** | Inline KPI cards, SVG charts, and study tables inside one 1,266-line file | Extract shared `StatTileRow`, `DistributionBarChart`, `RegimeBanner`, and mount alongside `ResearchDossierWorkbench`, `OptionsLabWorkbench`, and `FuturesLabWorkbench` | `tantra-ui-web` design `0003`, gap `0088` |

---

## 7. Non-Negotiable Architecture & Governance Invariants

1. **Strict Tier DAG (`L6 → L5 → L4 → L3 → L2 → L1 → L0`)**:
   - `tantra-core` (L0) defines pure data contracts (`ResearchDossier`, `CashFlowSchedule`, `OptionsFeasibility`, `FeeSchedulePort`) with zero upward deps.
   - `tantra-agent-*` (L3A) removes direct `tantra-ledger-allocation` and `tantra-market-pricing` dependencies from `tantra-agent-mcp`, calling pure ports implemented in `tantra-runtime` (L3B).
2. **Zero-Floats Everywhere**:
   - Every capital input (`₹1,00,000`, `₹10,000`), cash-flow leg, option strike/premium/payoff, GEX, PCR, futures basis/carry, fee breakdown, HHI, weight, and `XIRR` uses `rust_decimal::Decimal` / `decimal.Decimal` / `decimal.js` string-serialized on the wire.
3. **Zero Fabricated Data (`PortError::unavailable`)**:
   - If F&O contract master, intraday OI timeseries, continuous futures OI history, sector classification, or AMFI NAV data is missing in the local lakehouse, tools and UI workbenches surface explicit provenance banners / `PortError::Unavailable { capability, gap_ref }`—never synthetic live quotes or silent fake feeds.
4. **Non-Bypassable Pre-Trade Risk & Approval**:
   - Neither in-process Copilot nor external Claude/Gemini can auto-submit live orders from a research prompt. Research concludes at a verified `ResearchDossier` + risk-checked `TradePlan` staged into `ApprovalQueue` / `OrderPanelDock` requiring explicit human confirmation.
