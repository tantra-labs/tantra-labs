# 0039 — AI-First Dynamic 3-Column Workspace Projection, Dhan Portfolio/Basket Bridge & 15-Day Derivatives Research

**Status**: Ready for Implementation (2027-01-01; Operator Decisions Locked)  
**Target Scope**: Platform-wide (`root` + `tantra-core`, `tantra-ledger`, `tantra-market`, `tantra-exec`, `tantra-runtime`, `tantra-agent`, `tantra-ffi`, `tantra-ui-web`, `tantra-data`)  
**Complements**: [`0037`](./0037-systematic-categorized-api-architecture.md) (L2 Dhan ACL & `/api/v2` wire) and [`0038`](./0038-research-workbench-dynamic-ui-and-broker-bridge.md) (`niftyindices.com` strategy indices, `FreshnessPolicy`, `CredentialVault`, `ResearchWorker`, `ArtifactRenderer`)

---

## 0. Executive Summary & Objective

Turn the built-in AI assistant (`AgentPane` over `/api/acp`) into an **AI-first quantitative orchestration surface** that executes deterministic `Decimal` calculations and populates the Web UI's **Middle (`center` Dockview grid)** and **Right (`right` Dockview edge)** columns by server-minted `ArtifactId` reference—without ever hallucinating numbers in LLM prose or overwhelming the user with unsolicited inspector clutter.

Specifically, the built-in AI agent must execute end-to-end workflows such as:
1. **Live Dhan Portfolio Sync → Latest Strategic Index Diff → Netted `₹2,00,000` SIP + Sell Rebalance → Ready-to-Push Dhan Basket**:
   - Pull live Dhan Demat holdings (`/v2/holdings`), open F&O positions (`/v2/positions`), and cash (`/v2/fundlimit`) into the caller's portfolio.
   - Sync the latest `niftyindices.com` Strategic Index constituents (`data 0044`, `runtime 0082`) to detect **Index Drops** and **New Additions**.
   - Exit 100% of dropped index holdings at `OrderType::Market` (`target_qty = 0`, replacing `portfolio.rs:1098`'s `held_outside_universe` 422 rejection), recycle their post-fee proceeds + `₹2,00,000` SIP across retained and newly-added constituents, and **strictly net per canonical symbol** (`net_delta = target_qty - held_qty` so a `-2` sell and `+1` buy reduces to a single `SELL 1` leg—zero opposite-side duplicates).
   - Stage an atomic, `SharedRiskEngine`-gated `BasketApprovalTicket` checked against Dhan `/v2/margincalculator/multi` and `/v2/fundlimit` (displaying exact cash deposit delta and gating live push until Dhan balance covers net requirement, while allowing immediate Paper/draft staging).
2. **15-Day Portfolio Hedging, Net-of-Fee Arbitrage & Open-Ended `"etc"` Quant Research**:
   - Scan portfolio beta/concentration + upcoming 15-day events (`CorporateActions`, `EconomicCalendar`, `INDIAVIX`) to rank protective option structures (`DTE <= 15..30`, Black-76 Greeks, `SmartOiZoneDetector` walls, hedged vs. unhedged payoff curves).
   - Scan F&O underlyings (`DTE <= 15..30`) for **Cash–Futures Carry**, **Put–Call Parity / Box Spreads**, and **Calendar IV Spreads** net of full round-trip `IndiaFeeSchedule` statutory friction and bid/ask spread.
   - Execute custom zero-float `decimal.Decimal` Python calculations via `quant_python_compute` on the supervised `ResearchWorker` (`ffi 0020`, `runtime 0083`) for open-ended *"etc"* research.
3. **Natural-Language → Live Screener Tab Hydration & Multi-Tab Right Dock**:
   - Compile natural-language screening queries (e.g., *"list last-week's losers in midcap or in finance sector, running close to their 52-w low"*) into a canonical `ScreenerQuerySpec` supporting **compound `OR`/`AND` universe & sector algebra** (`index:niftymidcap150 ∪ cap:mid_cap ∪ sector:Financial Services`) and rich `Decimal` range/return metrics (`return_1w`, `pct_from_52w_low`, `pct_from_52w_high`, `adr_pct_20`, `rvol_20`, `EMA<n>`).
   - Project results either into a **non-singleton Middle-Column `ScreenerTabContent` tab** (with pre-populated editable filter pills and pre-hydrated `ArtifactId` rows) OR as a **compact symbol-driving tab in the Right Column's native multi-tab group** (so clicking rows drives the Middle `ChartCanvas` without losing chart context, with 1-click promotion between Right tab ↔ Middle Screener tab).
4. **AI-First Calm 3-Column Web UI Projection**:
   - **Left Column (`agent-copilot`)**: Concise narrative takeaways + per-turn `"Restore Columns"` snapshot chip.
   - **Middle Column (`center` `agent-canvas` + parameterized native tabs)**: Auto-populated calculation grids, multi-instance hydrated `Screener` tabs, strategic-index churn banners, drift waterfalls, payoff curves, and WASM `ChartCanvas` overlays (preserving user-opened `chart` tabs).
   - **Right Column (`right` multi-tab Dockview group)**: Governed by `RightFocusPolicy::{PreserveCollapsed, BackgroundTab, ActivateTab}` — stays **collapsed by default** on pure center research turns, or opens clean **dedicated tabs** (`ScreenResults` compact symbol-driver tab, `BasketPush` Dhan basket approval tab, or quiet `CalcInspector` background tab) instead of stacking overwhelming vertical clutter.
5. **Internal + Claude/Gemini Subscription & Custom MCP Parity (With or Without API License)**:
   - Works identically across **(a) Internal Local LLMs** (`llama.cpp`/`Ollama`/`vLLM` in `tantra.jsonc`, zero API license), **(b) Cloud API Licenses** (native Anthropic/Gemini/OpenAI providers via `CredentialVault`), **(c) Embedded Claude & Gemini Subscriptions inside `AgentPane`** (via official `claude-code-acp` and `gemini --experimental-acp` stdio subprocess hosts authenticating through the user's official CLI login with zero API key, provisioned automatically with Tantra's loopback `/api/v2/mcp` + user custom MCPs), and **(d) External Subscription Clients** (Claude Desktop / Claude Code / Gemini CLI connected to `/api/v2/mcp` or `tantra mcp`), plus **outbound `McpFederationRegistry`** so user-added custom MCP servers work across every mode.
   - Unifies `/api/v2/acp` and `/api/v2/mcp` UI updates over a **`Caller`-scoped `/api/v2/stream` `workspace` broadcast channel** so even external Claude/Gemini MCP sessions populate the open Web UI's Middle and Right columns live.

---

## 1. Context & Coordinated Gaps Covered

| Order | Tier / Repo | Gap | Summary |
|---|---|---|---|
| 1 | L0 `tantra-core` | [`0027`](../../tantra-core/docs/gaps/0027-workspace-projection-and-netted-basket-readiness-contracts.md) | `WorkspaceProjection` (`CenterPaneSpec` incl. `NativePanelHydration::Screener(ScreenerQuerySpec)`, multi-tab `RightDockTabSpec`, `RightFocusPolicy`), compound `UniverseExpr` (`OR`/`AND` across index/sector/market-cap), `BasketExecutionReadiness`, `IndexChurnAction`, and single-leg per-symbol basket netting invariant |
| 2 | L1 `tantra-ledger` | [`0035`](../../tantra-ledger/docs/gaps/0035-strategic-index-drop-market-exit-and-netted-sip-rebalance.md) | Zero-I/O strategic-index `SIP + Sell` allocator exiting dropped holdings at market (`target_qty = 0`), recycling post-fee/post-DP proceeds + SIP into retained/new constituents, and enforcing algebraic `target_qty - held_qty` single-leg netting |
| 3 | L2 `tantra-exec` | [`0021`](../../tantra-exec/docs/gaps/0021-missing-dhan-executor-and-broker-port-surface-expansion.md), [`0023`](../../tantra-exec/docs/gaps/0023-encrypted-credential-vault-and-openalgo-universal-gateway.md) | `tantra-exec-dhan` (`/v2/holdings`, `/v2/positions`, `/v2/fundlimit`, `/v2/margincalculator/multi`, `/v2/orders`, WS updates), `FileCredentialVault`, and `ResilientRouter` `SellFirstCashFreeing` / `BuyFirstMarginBenefit` wave basket pacer |
| 4 | L2 `tantra-market` | [`0031`](../../tantra-market/docs/gaps/0031-portfolio-15d-hedge-optimizer-and-net-fee-arbitrage-scanner.md) | Pure `Decimal` `PortfolioHedgeAnalyzer` (beta/event-aware 15-day protective option structures + payoff curves) and `ArbitrageOpportunityScanner` (15-day cash-futures carry, put-call parity/box, calendar spreads net of round-trip `IndiaFeeSchedule`) |
| 5 | L3 `tantra-runtime` | [`0084`](../../tantra-runtime/docs/gaps/0084-atomic-basket-staging-dropped-index-exit-and-derivatives-scan-routes.md) | Replace `portfolio.rs:1098` `held_outside_universe` 422 rejection with dropped-constituent market exit + strategic-index sync hook; expand `/api/v2/screener/scans` (`UniverseExpr` + 52W/return metrics); add `/api/v2/baskets/{propose,{id}/approve}`, `/api/v2/derivatives/{hedge-scan,arbitrage-scan}`, `/api/v2/acp` routing to `SubprocessAcpBackend` (`claude`/`gemini` subscriptions) with ephemeral `Caller`-scoped loopback MCP tokens, and `/api/v2/stream` `workspace` projection broadcast |
| 6 | L3 `tantra-agent` | [`0033`](../../tantra-agent/docs/gaps/0033-out-of-band-artifact-store-workspace-projection-and-dhan-derivatives-tools.md) | Bounded out-of-band `ArtifactStore`, `SubprocessAcpBackend` (`claude-code-acp` / `gemini --experimental-acp` subscription bridge), native `Anthropic`/`Gemini` API providers, outbound `McpFederationRegistry` (`mcpServers` custom MCPs), upgraded `catalog_screen`, and 7 new tools (`broker_portfolio_sync`, `portfolio_rebalance_plan`, `basket_stage_proposal`, `derivatives_hedge_scan`, `arbitrage_opportunity_scan`, `quant_python_compute`, `present_workspace`) preserving `R1–R4` |
| 7 | L5 `tantra-ui-web` | [`0100`](../../tantra-ui-web/docs/gaps/0100-ai-first-dynamic-middle-right-column-projection-and-dhan-basket-push.md) | Dual ACP + `/api/v2/stream` `workspace` listener in `WorkspaceProjectionStore` (supporting both in-app chat and external Claude/Gemini MCP sessions!), non-singleton parameterized `ScreenerTabContent` + Middle `agent-canvas`, multi-tab Right Dock (`ScreenResults`, **Dhan Basket Push Card**, `CalcInspector`), and `Settings → Assistant & Custom MCP` (Local · Subscription ACP · API Key · Custom MCP servers) |

---

## 2. Component Specifications & Execution Phases

### Phase 1 — L0 Projection/Basket Contracts, L1 Netted Strategic-Index Rebalance & L2 Dhan/Derivatives Engines
1. **L0 Kernel (`tantra-core` `0027`)**:
   - Extend `BasketLeg` & `OrderBasketProposal` (`artifact.rs`) with `limit_price`, `product`, `variety`, `estimated_fee`, `BasketExecutionSequence::{SellFirstCashFreeing, BuyFirstMarginBenefit, ParallelBounded}`, `BasketExecutionReadiness` (`net_cash_required`, `available_broker_cash`, `funding_delta`, `broker_margin_required`, `hedge_margin_benefit`, `edis_required`, `risk_precheck_passed`, `approval_ticket_id`), and `IndexChurnAction::{ExitedDrop, NewAddition, Trimmed, ToppedUp, Unchanged}`.
   - Enforce single-leg per canonical listing invariant (`OrderBasketProposal::try_new` rejects any basket containing both `Buy` and `Sell` for the same canonical `(exchange, symbol)`).
   - Add `WorkspaceProjection` (`projection.rs`) referencing server-minted `ArtifactId`s (zero raw numeric cells accepted from the LLM) and `RightColumnMode::{Collapsed, FocusedBasket, ExpandedInspector}`.
2. **L1 Strategic-Index Drop Exit & Netted `SIP + Sell` Allocator (`tantra-ledger` `0035`)**:
   - Given `held_qty`, `active_universe` (latest synced strategic index), `marks`, `cash`, `sip_amount` (`Decimal`), and `FeeSchedulePort`:
     - Identify `dropped = held_qty.keys() - active_universe` (`IndexChurnAction::ExitedDrop`, `target_qty = 0`) and `additions = active_universe - held_qty.keys()` (`IndexChurnAction::NewAddition`).
     - Compute exact whole-share target quantities over `active_universe` funded by `cash + sip_amount + net_post_fee_sell_proceeds` (accounting for `IndiaFeeSchedule` + per-scrip CDSL DP charge on every sell).
     - Emit strictly netted legs from `net_delta = target_qty - held_qty` (`< 0` → single `SELL`, `> 0` → single `BUY`, `== 0` → omitted); dropped exits carry `OrderType::Market`.
3. **L2 Dhan Broker Bridge (`tantra-exec` `0021, 0023`) & 15-Day Derivatives Scanners (`tantra-market` `0031`)**:
   - Land `tantra-exec-dhan` (`/v2/holdings`, `/v2/positions`, `/v2/fundlimit` with `"availabelBalance"` resilience, `/v2/margincalculator/multi`, `/v2/orders` 25-char `correlationId`, `wss://api-order-update.dhan.co`) and `ResilientRouter::execute_basket` wave sequencing (aborting Wave 2 fail-closed if Wave 1 fails).
   - Land zero-I/O `Decimal` `PortfolioHedgeAnalyzer` and `ArbitrageOpportunityScanner` in `tantra-market-compute` over `DTE <= 15..30` chains, continuous futures basis, events, and `IndiaFeeSchedule`.

### Phase 2 — L3 Runtime Atomic Basket Routes, Index-Aware Rebalance & Derivatives Endpoints (`tantra-runtime` `0084`)
1. Update `POST /api/v2/portfolios/{id}/rebalance` (`portfolio.rs`) to accept `sync_universe: bool` (triggering `0082` `NiftyIndicesProvider` refresh for `index:*` universes) and `exit_outside_universe: bool` (default `true`, replacing the `held_outside_universe` 422 rejection with `ExitedDrop` market sells + churn metadata).
2. Add `POST /api/v2/baskets/propose` and `POST /api/v2/baskets/{ticket_id}/approve`:
   - `propose` runs `SharedRiskEngine::check_basket`, queries Dhan `/v2/margincalculator/multi` + `/v2/fundlimit` + eDIS/`availableQty`, and persists an atomic TTL-bound `BasketApprovalTicket` (`409` on expired or portfolio-revision drift).
   - `approve` checks live Dhan cash sufficiency when destination is `live` (refusing fail-closed with exact funding shortfall if the ₹2L SIP deposit hasn't settled in Dhan yet, while permitting `paper`), then dispatches via `ResilientRouter::execute_basket`.
3. Add `POST /api/v2/derivatives/hedge-scan` and `POST /api/v2/derivatives/arbitrage-scan`, and upgrade `/api/v2/screener/scans` (`screener.rs`) to evaluate `UniverseExpr` (`OR`/`AND` unions over `state.universes` + `state.classifications` `sector`/`market_cap`) and exact `Decimal` range/return metrics (`return_1d/1w/1m/3m/6m/1y`, `high_52w`, `low_52w`, `pct_from_52w_low`, `pct_from_52w_high`, `range_pos_52w`, `EMA<n>`, `adr_pct_20`, `rvol_20`); regenerate `openapi.v2.json` and all generated clients (`scripts/check_openapi_drift.py`).

### Phase 3 — L3 Dual ACP/MCP Projection Bus, Subscription CLI Bridge, Custom MCP Federation & Dynamic Tools (`tantra-agent` `0033` + `tantra-runtime` `0084`)
1. **Out-of-Band `ArtifactStore` + `Caller`-Scoped `/api/v2/stream` `workspace` Channel**:
   - Pair `EvidenceStore` (`0031`) with a bounded per-session `ArtifactStore` (`64` artifacts / `16 MiB` cap).
   - Emit `artifact_registered` and `workspace_projection_updated` **both** inline on ACP `ToolCallUpdate._meta.tantra` **and** over a `Caller`-scoped `/api/v2/stream` `workspace` channel whenever tools execute via `/api/v2/acp` *or* `/api/v2/mcp`—so external Claude Desktop, Claude Code, and Gemini CLI subscription sessions drive the live Web UI columns identically to in-app chat.
2. **Subscription CLI ACP Bridge (`Zero API Key`) + Native API Providers + Custom MCP Federation**:
   - Add `SubprocessAcpBackend` in `tantra-agent-acp` (using `AcpClient` over stdio) to host official local **`claude-code-acp`** and **`gemini --experimental-acp`** subscription CLIs directly behind `/api/v2/acp` (minting an ephemeral per-session `Caller`-scoped loopback `/api/v2/mcp` token + forwarding user `mcpServers` in `NewSessionRequest`, using official CLI login with zero auth hacks or API keys), alongside native `AnthropicMessagesProvider` / `GeminiProvider` in `tantra-agent-llm` for API-key users.
   - Add `McpFederationRegistry` in `tantra-agent-mcp` (`tantra.jsonc` `mcpServers` + `Settings` CRUD) mounting user-configured custom `stdio` and Streamable-HTTP MCP servers into internal `ToolRegistry` (with `0032` prompt-injection trust envelopes and `ToolRisk` gates) and forwarding them to ACP subscription hosts.
3. **Dynamic Tool Suite (`tantra-agent-chat-tools` + `tool_runtime.rs`, Zero `R1–R4` Violations)**:
   - Upgrade `catalog_screen` (`UniverseExpr` + `ScreenerQuerySpec` artifact emission) and implement `broker_portfolio_sync`, `portfolio_rebalance_plan`, `basket_stage_proposal` (`ToolRisk::Trade`, server-side `prev:<call_id>.proposal` resolution), `derivatives_hedge_scan`, `arbitrage_opportunity_scan`, `quant_python_compute` (`ResearchWorker` `@tantra.extension` sandbox), and `present_workspace`.

### Phase 4 — L5 AI-First Dynamic 3-Column Web UI (`tantra-ui-web` `0100`)
1. Extend `acp-bridge.ts`, `workspace-bus.tsx` (`/api/v2/stream` `workspace` listener, deduped by `projection_id`), and `chat-threads-store.ts` to capture streamed `artifacts` and `WorkspaceProjection` snapshots from **both** in-app `/api/acp` turns (Local LLM, API Key, or embedded Claude/Gemini Subscription ACP) **and** external Claude Desktop / Gemini CLI `/api/v2/mcp` calls, plus ship `Settings → Assistant & Custom MCP` (backend selector, custom `mcpServers` manager, and 1-click Claude/Gemini MCP config copy).
2. Add `WorkspaceBus.applyAgentProjection` driving `DockviewWorkspace.tsx`:
   - **Middle Column (`agent-canvas` + non-singleton parameterized `screener:<id>`)**: Renders `ArtifactRenderer` (`0098`) tabs/splits AND opens live, editable `ScreenerTabContent` tabs hydrated from `ScreenerQuerySpec` + `preload_artifact_id` (zero duplicate scan) without closing existing `chart` panels.
   - **Right Column (multi-tab `right` Dockview group)**: Honors `RightFocusPolicy::{PreserveCollapsed, BackgroundTab, ActivateTab}` — supports injecting compact symbol-driving **`ScreenResults` tabs** (clicking any row drives Center `ChartCanvas`; 1-click **`Open in Screener Tab ↗`** promotes to Center), focused **`BasketPush` tabs** (**Dhan Basket Push Card** with wave breakdown, Dhan cash delta gate badge, eDIS check, **[Approve & Push Basket to Dhan]**), and quiet background **`CalcInspector` tabs**.

### Verification Gates
- `tantra-agent-chat/tests/dependency_rules.rs` (`R1`–`R4`) untouched and green.
- Property tests verifying `OrderBasketProposal` never emits both `Buy` and `Sell` for any canonical symbol and `sum(net_trades) + fees <= cash + sip_amount + sell_proceeds`.
- Negative security tests: expired/revision-drifted basket approval (`409`), insufficient Dhan live cash gate, Wave-1 failure aborting Wave-2 short legs, and LLM prompt-injection unable to mutate `prev:` staged basket legs.
- Full workspace gates: `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make prod` (one workspace at a time), `npx tsc --noEmit && npm run lint && npx vitest run`, `python3 scripts/check_openapi_drift.py`, and `python3 scripts/check_backlog.py`.
