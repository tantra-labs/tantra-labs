# 0007 — Autonomous, Verifiable, Portfolio-Aware Research & Live UI Workbench Across L0–L6

**Status**: Proposed Architecture Design (Planning-Only — No Code Landed)
**Date**: 2026-11-28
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
| **UC2** | *"I have ₹10,000 — is that a good Options trade I can take?"* | Small-capital derivatives suitability & feasibility: NSE lot-size × premium vs ₹10,000 cap, SPAN+exposure margin for spreads/shorts, round-trip statutory + flat brokerage drag (`₹40` on `₹10,000` = `40 bps` capital drag, often `3–8%` of option premium), theta decay, break-even vs IV `1σ` move, and SEBI/risk refusal when unviable. | **Options Feasibility & Trade Dossier**: Lot-cost & margin gate table, round-trip `FeeBreakdown` drag meter, exact-`Decimal` payoff + Greeks + break-even chart, historical IV/move study, and **either** a verified defined-risk trade **or** an explicit `SuitabilityVerdict::Refused` with mathematical proof and capital-appropriate alternatives. |
| **UC3** | *"Expecting ₹10,000 monthly savings for 2 yrs, find me swing / better diversified trade."* | Multi-period recurring cash-flow (`24 × ₹10,000` IST schedule = `₹2,40,000` cumulative inflow) combining core diversification (anti-accumulation against existing holdings) with a systematic swing sleeve, carry-forward cash, 24× transaction friction, `XIRR` (`MWRR`) vs `TWRR`, and drawdown stress. | **Recurring Savings & Swing Diversification Dossier**: 24-month `CashFlowSchedule` simulator, core-vs-swing sleeve split, historical cash-flow backtest + block-bootstrap fan chart (`XIRR`, `TWRR`, max DD, cash drag), existing-portfolio de-concentration proof (HHI, effective-$N$, Euler risk share), and monthly execution playbook. |

---

## 2. Seven Root Architectural Gaps Discovered in Codebase Audit

1. **Three Disconnected Portfolio Worlds ([root gap 0030](../gaps/0030-portfolio-state-fragmentation-across-ui-runtime-ledger.md))**:
   - `tantra-ui-web/src/lib/portfolios-store.ts` keeps user holdings/transactions in browser `localStorage` (`tantra.portfolios.v1`) synced as an opaque JSON blob inside `Profile`, computing HHI / Euler risk in TypeScript (`portfolio-risk-math.ts`).
   - `tantra-runtime-api-rest/src/portfolio.rs` returns **`501 not_implemented`** on `GET /portfolio`, `/accounts`, `/positions`, `/holdings`; `portfolio_store.rs` also carries `pub leverage: f64` (Zero-Floats violation) and sync `std::fs` + `std::sync::Mutex`.
   - `tantra-agent-chat-tools` (`portfolio_view`) queries `SharedLedger` (`LedgerPortfolioReader`), which only sees OMS `rest-api` fills—never the user's held equity/ETF/MF portfolio.
2. **Split-Brain Tool Surface Between External MCP & In-Process Chat ([root gap 0031](../gaps/0031-mcp-chat-tool-split-and-external-agent-ui-blindness.md))**:
   - `McpServer` (`tantra-agent-mcp/src/server.rs`) exposes 28 quant/job/library tools (`tantra_portfolio_optimize`, `tantra_walk_forward`, `tantra_price_derivatives`, `run_backtest`, `present_view`) **but zero portfolio, screener, quote, option-chain, F&O contract, fundamental, mutual-fund, or `trade_plan` tools**. External Claude/Gemini cannot read the user's portfolio or screen NSE instruments.
   - Conversely, `tantra-agent-chat-tools` has 36 market/portfolio/screener/fundamental/loop tools **but lacks** two-tier MCP gateway discovery (`tantra_search_tools` / `tantra_describe_tool`) and the MCP quant/validation engines (`tantra_portfolio_optimize`, `tantra_multi_period_optimize`, `tantra_walk_forward`, `tantra_monte_carlo`, `tantra_price_derivatives`, `run_backtest`), while `strategy_suggest` remains a stub (`tantra-agent` plan `0014`).
   - `tantra-agent-mcp/Cargo.toml` directly links `tantra-ledger-allocation` and `tantra-market-pricing`, violating Agent Tier Rules R1/R4 (only `tantra-agent-chat-tools` had a narrow `tantra-ledger-*` exception, and zero `tantra-market-*` crates are permitted in `tantra-agent-*`).
3. **External MCP Isolation & Dropped `DisplayBlock`s in Web UI ([root gap 0031](../gaps/0031-mcp-chat-tool-split-and-external-agent-ui-blindness.md))**:
   - `mcp_stdio_server` runs as an isolated stdio process; tool outputs and `present_view` calls never reach `tantra-runtime` or the open browser/TUI **Research** tab.
   - `AgentPane.tsx` still speaks bespoke `/api/chat` (`/ws/chat`) instead of ACP (`/api/v2/acp`), extracts only `OverlayScene` and `CodeDiff`, and **drops `DisplayBlock::{View, Table, MetricGrid, Chart, Alert}`**. `WorkspaceBus` has no `ResearchDossier` channel.
4. **Closed-Book-Only Optimization & Backtesting ([root gap 0032](../gaps/0032-missing-cashflow-sip-simulation-and-options-capital-suitability.md))**:
   - `tantra-ledger-allocation::mpo` assumes fixed unit weights ($\sum w_i = 1$) with zero periodic deposits and no `Constraint::GroupBounds` (sector/asset-class caps) or incremental `ConcentrationDelta` against held positions.
   - `tantra-ledger-performance` has `TWRR`/Sharpe/Sortino over closed trades but no exact-`Decimal` money-weighted return (`XIRR` / `MWRR`) over dated external cash flows.
   - `tantra-runtime-backtest` and `tantra-exec-paper` lack scheduled periodic cash deposits (`CashFlowSchedule`) and multi-asset swing rotation with carry-forward cash.
5. **Missing Small-Capital Options Suitability & Lot/Fee-Drag Gate ([root gap 0032](../gaps/0032-missing-cashflow-sip-simulation-and-options-capital-suitability.md))**:
   - No deterministic pre-proposal or pre-trade gate checks `lot_size × premium <= budget`, hedged-spread vs naked-short SPAN margin, round-trip Indian F&O statutory + brokerage fee drag bps against small capital (`₹10,000`), or break-even underlying move vs IV-implied expected move (`1σ`).
   - Runtime lakehouse currently loads 3,768 NSE equities and 0 NFO contracts until `tantra-data` F&O bhavcopy + lot-size projection lands.
6. **No Canonical Verifiable `ResearchDossier` Wire Contract**:
   - Agent narratives are free-form markdown; there is no closed-schema `ResearchDossier` (`deny_unknown_fields` / `JsonSchema`) binding every displayed metric, chart, payoff curve, and trade candidate to a `VerificationReceipt` (`lakehouse_commit_sha`, `backtest_run_id`, `tool_call_hashes`, `fee_schedule_id`, `as_of`).
7. **Manual-Only Research Tab (`ExperimentalAnalysisTab.tsx`)**:
   - Dockview panel `"analysis"` (`Research` tab) renders a 1,266-line single-symbol manual study view with no **Research Dossier Workbench** mode to render multi-candidate capital deployment, options feasibility/payoff, or 24-month SIP/swing plans pushed by an agent.

---

## 3. Target End-to-End Architecture (Dual-Mode LLM Parity Across L0–L6)

```mermaid
flowchart TB
    subgraph Clients["LLM & Workstation Clients"]
        ExtLLM["External LLMs\n(Claude Code/Desktop, Gemini CLI,\nCursor, Zed via MCP)"]
        InProcUI["tantra-ui-web (Dockview)\nResearch Tab + Copilot + Portfolio"]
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

## 5. Atomic Design Inventory for the Research Tab (`tantra-ui-web` & `tantra-ui-core`)

Full component props and state specification live in [`tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md`](../../tantra-ui-web/docs/design/0003-agent-driven-research-tab-atomic-design-and-deduplication.md). Summary of required UI building blocks:

### 5.1 Atoms (`src/components/atoms/research/`)
- `VerificationSealBadge`: Cryptographic provenance pill (`Verified · Run #… · Commit sha256:…` | `Unavailable` | `Refused`) opening receipt details on click.
- `SuitabilityVerdictPill`: Semantic status badge (`Suitable`, `Conditional — High Fee Drag`, `Refused — Capital / Lot / Margin Breach`).
- `DeltaMetricChip`: Before → After numeric comparison chip (`HHI 0.38 → 0.16`, `N_eff 2.6 → 6.2`, `Sector IT 62% → 34%`) using `decimal.js` formatting only.
- `FeeDragMeter`: Horizontal stacked bar showing statutory STT, brokerage, exchange/SEBI/stamp/GST bps vs expected edge.
- `ConfidenceGateDot`: Six-gate statistical audit indicator (`DSR`, `PBO`, `WFE`, `Holdout`, `Bootstrap`, `CostStress` from `tantra_core::analytics::ValidationBlock`).
- `UseCaseModeTag`: Pill identifying dossier archetype (`₹1L Lump-Sum`, `₹10k Options Check`, `₹10k/mo × 24m SIP + Swing`).

### 5.2 Molecules (`src/components/molecules/research/`)
- `AgentThoughtTimelineBar`: Compact live progress strip inside the Research tab showing active MCP/ACP tool steps (`1. Portfolio Audit ✓ → 2. Screen ✓ → 3. Walk-Forward ✓ → 4. Risk Gate ✓`).
- `PortfolioBeforeAfterCard`: Side-by-side holdings/sector/asset-class allocation bars, HHI, $N_{\text{eff}}$, max single-stock weight, and single-point accumulation warnings.
- `CandidateTradeCard`: Ranked trade/investment card with discrete whole-share qty, entry/SL/target (`TradePlan`), `FeeBreakdown`, 6-gate badge row, correlation to existing portfolio, and `"Stage in Order Ticket"` CTA.
- `OptionsFeasibilityCard`: Lot size × ask vs budget check, SPAN+exposure margin box, round-trip ₹40+statutory fee drag %, theta/day bleed, and break-even vs `1σ` IV move comparison.
- `PayoffBreakEvenChart`: Exact-`Decimal` SVG/Canvas multi-leg option payoff at expiry + `T+n` curve with break-even markers, max-profit/max-loss callouts, and ±1σ IV cone.
- `SipCashflowScheduleCard`: Interactive 24-month contribution & rebalance table/chart (`Cumulative Invested ₹2,40,000`, `Simulated Ending Value`, `XIRR`, `TWRR`, carry-forward residual cash, core vs swing sleeve weights).
- `ProvenanceReceiptDrawer`: Slide-over inspector displaying `VerificationReceipt` (`lakehouse_commit_sha`, `as_of_ist`, `backtest_run_id`, `tool_call_audit_hashes`, `fee_schedule_version`, `"Re-verify Run"` button).

### 5.3 Organisms (`src/components/organisms/research/`)
- `ResearchWorkbenchHost`: Top-level container mounted by Dockview `"analysis"` (`Research` tab), switching cleanly between **AI Research Dossiers** (live-streamed from in-process Copilot or external Claude/Gemini MCP, with dossier history switcher) and **Manual Statistical Studies** (refactored `ExperimentalAnalysisTab`).
- `CapitalDeploymentDossierView` (**UC1**): Portfolio baseline + screened QVM/regime candidates + discrete ₹1,00,000 allocation basket + walk-forward equity/drawdown curve + before/after diversification proof.
- `OptionsSuitabilityDossierView` (**UC2**): Capital/lot/margin gate verdict + `PayoffBreakEvenChart` + fee-drag stress table + historical underlying move distribution + defined-risk spread / ETF fallback cards.
- `RecurringSavingsDossierView` (**UC3**): 24-month `CashFlowSchedule` fan chart + `XIRR` vs benchmark comparison + core-diversifier vs swing-rotation sleeve breakdown + monthly execution calendar.
- `PortfolioConcentrationMatrix`: Reusable organism shared between `PortfolioRiskTab` and `ResearchWorkbenchHost` rendering correlation heatmap + marginal Euler variance contribution before/after proposed trades.

---

## 6. Cross-Workspace De-Duplication & Refactoring Matrix

| Duplicate / Monolith Surface | Current Fragmented Locations | Canonical Target Owner | Action Tracked In |
|---|---|---|---|
| **Position Sizing Math (4×)** | `tantra-core::sizing`, `tantra-agent-chat-tools/src/calc.rs` (buggy `<= 0.1` heuristic & uncapped `position_value`), `tantra-ui-core`, `tantra-strategies/strategies/sizing.py` | **L0 `tantra-core::sizing`** + **L1 `tantra-risk::sizing_gate`** | `tantra-agent` gap `0022`, `tantra-ui` gap `0012`, `tantra-strategies` gap `0011`/`0019` |
| **Indian Statutory Costs (4×)** | `tantra-market-finance::india::costs` (canonical), `tantra-agent-chat-tools/src/calc.rs` (stale hardcoded rates), `tantra-ui-core`, `tantra-ui-web/src/lib/indian-charges.ts` | **L0 `FeeSchedulePort`** implemented once by **L2 `tantra-market-finance::india::costs`**, served via runtime/WASM | `tantra-core` gap `0012`, `tantra-market` gap `0017`, `tantra-agent` gap `0022`, `tantra-ui` gap `0012` |
| **Portfolio Stores (3×)** | `tantra-ui-web` `portfolios-store.ts` (`localStorage`), `tantra-runtime` `portfolio_store.rs` (`501` + `f64` + sync fs), `SharedLedger` (`LedgerPortfolioReader`) | **L3B `tantra-runtime` SQLx-backed `PortfolioService`** + **L1 `tantra-ledger-portfolio`** valuation | Root gap `0030`, `tantra-runtime` gap `0040`, `tantra-ui-web` gap `0090` |
| **Portfolio Risk, HHI & Euler Attribution (2×)** | `tantra-ui-web/src/lib/portfolio-risk-math.ts` + `/api/portfolio-risk` (TypeScript) vs `tantra-core::quant` + `tantra-ledger-allocation` | **L1 `tantra-ledger-allocation::concentration`** + **L0 `tantra-core::quant`**, exposed via `/api/v2/portfolios/{id}/risk` | `tantra-ledger` gap `0023`, `tantra-runtime` gap `0040`, `tantra-ui-web` gap `0090` |
| **MPO Bounds Setup (2×)** | `tantra-ledger-allocation/src/mpo.rs::ordered_bounds` vs `src/lib.rs::prepare_input` | Single shared `prepare_constraints` helper in `tantra-ledger-allocation` | `tantra-ledger` gap `0024` |
| **MCP vs Chat Tool Registration (2×)** | `tantra-agent-mcp/src/{tools,server}.rs` (28 tools) vs `tantra-agent-chat-tools` (36 tools) + direct R4-violating crates in `tantra-agent-mcp` | Unified **`ToolCatalog`** in `tantra-agent-core` + port adapters in `tantra-runtime` | Root gap `0031`, `tantra-agent` gap `0022`, `tantra-runtime` gap `0041` |
| **Chat WebSocket vs ACP Protocol (2×)** | Bespoke `/ws/chat` + `/api/chat` in `AgentPane.tsx` vs canonical `/api/v2/acp` (`tantra-agent-acp`) | **`GET /api/v2/acp`** everywhere (`tantra-tui`, `tantra-cli`, `tantra-ui-web`, `tantra-ffi`) | `tantra-agent` plan `0019` + gap `0022`, `tantra-ui-web` gap `0089` |
| **Hardcoded Float Mock Organism** | `tantra-ui-web/src/components/organisms/WatchlistResearch.tsx` (690 lines of `CRYPTO:BTCUSDT`/`NASDAQ:NVDA` float mocks) | **Delete/retire** in favor of live watchlist & `ResearchWorkbenchHost` components | `tantra-ui-web` gap `0090` (closes root gap `0012` violation) |
| **1,266-Line `ExperimentalAnalysisTab` Monolith** | Inline KPI cards, SVG charts, and study tables inside one 1,266-line file | Extract shared `StatTileRow`, `DistributionBarChart`, `RegimeBanner`, and mount alongside `ResearchDossierWorkbench` | `tantra-ui-web` design `0003`, gap `0088` |

---

## 7. Non-Negotiable Architecture & Governance Invariants

1. **Strict Tier DAG (`L6 → L5 → L4 → L3 → L2 → L1 → L0`)**:
   - `tantra-core` (L0) defines pure data contracts (`ResearchDossier`, `CashFlowSchedule`, `OptionsFeasibility`, `FeeSchedulePort`) with zero upward deps.
   - `tantra-agent-*` (L3A) removes direct `tantra-ledger-allocation` and `tantra-market-pricing` dependencies from `tantra-agent-mcp`, calling pure ports implemented in `tantra-runtime` (L3B).
2. **Zero-Floats Everywhere**:
   - Every capital input (`₹1,00,000`, `₹10,000`), cash-flow leg, option strike/premium/payoff, fee breakdown, HHI, weight, and `XIRR` uses `rust_decimal::Decimal` / `decimal.Decimal` / `decimal.js` string-serialized on the wire.
3. **Zero Fabricated Data (`PortError::unavailable`)**:
   - If F&O contract master, live option chain, sector classification, or AMFI NAV data is missing in the local lakehouse, tools return typed `PortError::Unavailable { capability, gap_ref }` rendered as an explicit `Unavailable` receipt badge—never synthetic quotes, fake IVs, or sine-wave bars.
4. **Non-Bypassable Pre-Trade Risk & Approval**:
   - Neither in-process Copilot nor external Claude/Gemini can auto-submit live orders from a research prompt. Research concludes at a verified `ResearchDossier` + risk-checked `TradePlan` staged into `ApprovalQueue` / `OrderPanelDock` requiring explicit human confirmation.
