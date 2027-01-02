# 0027 — Clearing the backlog of gaps and plans

**Status**: Active (rewritten 2026-12-29). Phases A–H (steps 0–6, 9–36, 38–46) and step 7 (`0028`) are **complete**. This rewrite reflects the workspace as of **2026-12-29**, evaluates the relevance of all remaining `docs/{plans,gaps}` documents, and orders the remaining work.

## 0. Executive Summary & Objective

The original burn-down (steps 0–46) closed all critical safety, `Decimal` parity, OpenAPI/client SSOT, audit-sink, TradeManager, Mammoth-Footprint, Pine visual DSL, and session-lease gaps. What remains falls into three buckets:

1. **Operator-gated live readiness (§3)**: Dhan read-only credentials, NSE price-band verification, and manual TUI/browser checks.
2. **New capability roadmaps (§2)**: AI-driven screening/Strategy Builder/recommendation (`root plan 0035`) and Livermore Market Key & pivotal-point trading (`root plan 0034`), plus pre-live REST hardening (`runtime 0075`).
3. **Conditional / legacy backlog (§4)**: Remaining architectural, multi-market, and reference docs evaluated for current relevance as of 2026-12-29.

### Rules

1. **One step at a time, provider first (L0 → L6).** A step starts when its dependencies are closed.
2. **One Rust workspace builds at a time.** Never `tantra-runtime` and `tantra-ffi` together; run server test binaries one by one.
3. **Step exit gate**: `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, targeted tests, `make prod`, gap doc deleted, index + this plan updated, one commit per repo.
4. **OpenAPI order**: after any REST change, regenerate `openapi.v2.json`, then `tantra-ui-web/src/lib/api-schema.d.ts`, Python client models, and docs reference (`scripts/check_openapi_drift.py` green).

---

## 1. Completed Baseline (2026-12-21 to 2026-12-28)

- **Phases A–C (Steps 0–6, 9–21)**: Exact `Decimal` quotes/ticks, daily-loss limit & IST reset, synthetic OCO stops, stream-gap fill recovery, durable order ledger & approvals, PostgreSQL CI parity, risk field locking, `SCHEMA_VERSION` 24, `Decimal` instrument lot/tick/strike, unified `AuditSink` hash-chained trail, single `RouteTable` + `openapi.v2.json` + 5 generated clients, and `tantra-agent` dossier/audit wiring.
- **Phases D–E (Steps 22–30)**: FFI `Decimal` boundary, Python wheel packaging, `LICENSE`/`THIRD_PARTY_NOTICES.md`/CI workflows, `tantra-exec` wire/fee parity, `tantra-adapters` `OrderWireMap`, `tantra-ffi-py` decoupled from `axum`/`tower` onto `tantra-runtime-engine::inproc`, and 14 stale `design-review` plans retired.
- **Phases F–H (Steps 31–36, 38–46)**: Parameterized `/api/v2/backtests` + `EqualWeightLotSipRebalancer`, `TradeManager` + 4 presets, `/api/v2/alerts/*` + `ScreenerPort`/`WatchlistPort`, `PatternAnalyzer` causal fix, `Mammoth-Footprint` (L0→L6), and Pine-ergonomic `OverlayScene` + `Series[T]`/`PlotContext` DSL.
- **Phase I (Step 7 & Step 8 code items)**: `SessionLease` + `HttpEgressCheck` gateway, `restore_oms` pending flags, `Supervisor::health()` `/readyz`, SSE drain, `server.live` config, and startup/periodic holdings mismatch checks.

---

## 2. Active & Next-Up Work

| Step | Scope | Work | Size | Needs |
|---|---|---|---|---|
| 8 | runtime 0053, 0054, 0055, 0074 | Connect Dhan read-only, import holdings, watched minimal-qty trial (`runtime 0053`); verify NSE price-band ingest (`runtime 0054`); close live-broker backing (`runtime 0055`); optional OTLP exporter (`runtime 0074` item 3) | L | operator (§3) |
| 47 | runtime 0075 | Per-caller/strategy SEBI `AlgoId` (retire `REST_ALGO_ID`) and cap `dispatch.rs` body reads before multi-caller REST | S | — |
| 48 | root plan 0035; core 0022, runtime 0077, agent 0030 | **AI Screening, Strategy Builder & Recommendation**: declarative `StrategyBuilderSpec` IR, ephemeral `Caller`-scoped portfolios, multi-symbol Strategy Builder eval/sweep, bulk technicals snapshot, diagnostic attribution, and session `record_trial`/`compare_trials` scratchpad | L | — |
| 49 | root plan 0034; core 0021, risk 0020, market 0027, runtime 0076, strategies 0023 | **Livermore Market Key & Pivotal Trading**: 6-column `MarketKeyState`, `Reversal`/`Continuation` pivotal points, volume & sector-breadth confirmation, `TIME_STOP`, `livermore_pyramid` preset, opt-in `NoAveragingDown` guard, and `OverlayScene` visuals | L | — |
| 50 | root plan 0037; core plan 0010, core 0023, 0025; data plan 0014, data 0042, 0043 | **Systematic API Architecture Ph P1 (L0 Kernel & L6 Symbology/Lakehouse)**: L0 Phase 1 closed; remaining L3/L5 adoption of DP charge in `FeeBreakdown` (`core 0023`) & `BrokerSymbolRef` / `Provenance` (`core 0025`), unified 14-col `Decimal128` Lakehouse v3 bar schema, Dhan/Zerodha/AngelOne scrip-master `broker_symbol_xref`, and historical/expired-options providers | L | — |
| 51 | ledger 0031 | **Systematic API Architecture Ph P2 (L1 Risk & Ledger Follow-Up)**: risk & ledger P2 plans closed (`2026-12-30`); remaining FY pre-2018 grandfathering, tax-liability estimates, and leap-year holding-period clean-up (`ledger 0031`) | S | Step 50 |
| 52 | market plan 0010, market 0028, 0029, 0030; exec plan 0006, exec 0021, 0022 | **Systematic API Architecture Ph P3 (L2 Market & Execution — Dhan, Zerodha, AngelOne)**: ship `tantra-exec-dhan` + `tantra-market-angelone` + Dhan `twentydepth`, retire shadowed store ports, fix `Mode::Quote`/`Oi` drops, live NFO option chain + Black-76 Greeks (`market 0028, 0030`), fix Zerodha `NFO`/`CDS` + AngelOne `getRMS`/`"MARGIN"` + partial-fill VWAP + `FreezeLimitCatalog` + audited crypto, and add GTT/Super/margin/holdings/position-convert/kill-switch ACLs | XL | Steps 50–51 |
| 53 | root 0035; runtime plan 0020, runtime 0078, 0079, 0080, 0081; agent plan 0023, agent 0031, 0032 | **Systematic API Architecture Ph P4 (L3 Runtime `/api/v2`, `/stream` & Agent ACP/MCP)**: eliminate all 89/25 `AnyValue` & `null` OpenAPI entries, unify `EXCHANGE:SYMBOL` paths & `API_VERSION = "v2"`, land C1–C10 trading/GTT/Super/margin/funds/options/postback routes + per-portfolio tax/fee reports (`runtime 0078`), mode-aware `/stream` + 3-state `SessionHealth`, and two-tier `load_tool`, `prev:` chaining & expiring `ActionProposal`s | XL | Step 52 |
| 55 | root plan 0038; root 0037; core 0026; data 0044; ledger 0034; runtime 0082 | **Research Workbench Wave R1 (Priority — Living Data, `niftyindices.com` Strategy Indices & Dip-Aware Capital Deployment)**: `FreshnessPolicy` & `CapitalDeploymentPolicy` kernel contracts, `NiftyIndicesProvider` covering all NSE Strategy/Broad/Sector/Thematic indices + PIT `carry_forward_memberships` + incremental EOD/intraday sync, zero-I/O drawdown/VIX/RSI dip-tranche & dry-powder allocator, `LakehouseHotReloader`, `DataFreshnessDaemon`, fail-closed rebalance freshness gate, and `POST /api/v2/universes/{sync,import}` | L | — |
| 56 | exec 0023; adapters 0023; runtime 0083 | **Research Workbench Wave R2 (Broker Credential Vault, OpenAlgo/Plugin Execution & Multi-Broker/CAS/CSV Portfolio Import)**: Argon2id+AES-GCM `FileCredentialVault` + dynamic `BrokerCredentialSchema`, `tantra-exec-openalgo` universal broker gateway, risk-gated Python community plugin schemas & holdings sync, write-only `/api/v2/brokers/*` vault endpoints, and ISIN-mapped `POST /api/v2/portfolios/{id}/import/{preview,commit}` (Broker API + CDSL/NSDL CAS + Broker CSV/tradebook dated FIFO tax lots) | L | Step 55 |
| 57 | ffi 0020; ui-web 0098, 0099; ui 0021 | **Research Workbench Wave R3 (Python `@tantra.extension` Worker & Dynamic Schema/Artifact UI — De-SaaS)**: Arrow IPC `@tantra.extension` SDK & supervised `ResearchWorker` (`/api/v2/extensions/*`), purge SaaS billing chrome/fake editors/hardcoded TS strategy arrays, ship `ExtensionFormRenderer` + `ArtifactRenderer` + live Python Lab + Universe Manager + Dip-Deployment Studio + Broker Vault & Portfolio Import Wizard, and CLI/TUI parity (co-executed with Step 54 so L4–L5 UI/SDK is built dynamically once) | XL | Steps 53, 56 |
| 58 | root plan 0039; core 0027; ledger 0035; market 0031; runtime 0084; agent 0033; ui-web 0100 | **AI-First Dynamic 3-Column Workspace Projection, Dhan Basket Bridge & 15-Day Derivatives Research**: L0 `WorkspaceProjection` + single-symbol basket netting invariant + `BasketExecutionReadiness`, L1 strategic-index dropped-constituent market exit + netted `SIP + Sell` allocator, L2 15-day `PortfolioHedgeAnalyzer` & net-of-fee `ArbitrageOpportunityScanner`, L3 atomic `/api/v2/baskets/{propose,{id}/approve}` (with Dhan `/v2/fundlimit` cash-delta gate & wave pacing) + `/api/v2/derivatives/{hedge-scan,arbitrage-scan}`, L3 out-of-band `ArtifactStore` + 7 dynamic agent tools (incl. `quant_python_compute` & AI-first `present_workspace`), and L5 Middle `agent-canvas` + calm Right `agent-inspector` (**Dhan Basket Push Card**) | XL | Steps 52, 55, 56, 57 |
| 54 | root 0036; ffi plan 0007, ffi 0018, 0019; adapters plan 0006, adapters 0021, 0022; ui plan 0013, ui 0019, 0020; ui-web plan 0021, ui-web 0096, 0097; strategies plan 0009, strategies 0024, 0025; examples plan 0007, examples 0015; docs plan 0008, docs 0008 | **Systematic API Architecture Ph P5 (L4–L6 Polyglot SDKs, Broker Consolidation, UIs, Strategies & Docs)**: full generated Python `Client`/`AsyncClient` + Arrow `PyCapsule` + Rust-backed `tantra.adapters` (retiring un-audited Python broker duplication & fake stubs), CLI/TUI/WASM 70-indicator + Black-76 parity, zero-synthetic dynamic web workstation + trading/margin UX + `/acp` cutover, `StrategyContext` smart/multi-leg API + `vyapaar_*` deletion, runnable tutorials, and 12-category OpenAPI/broker ACL reference | XL | Steps 53, 57 |

---

## 3. Only a Person Can Do These

| Item | What is needed |
|---|---|
| runtime 0053 | Broker chosen: **Dhan, read-only**. Needed: credentials, accounts, opening cash, and watched first trial. |
| runtime 0054 | Run NSE price-band ingest and compare three symbols against the NSE website. |
| SQLite vs PostgreSQL | Operator chose SQLite unless a hard requirement appears. Decide whether to drop PostgreSQL code/migrations (multi-replica needs it: `runtime 0064`, `root plans 0022, 0023`). |
| risk 0015 | Measure latency tail on isolated CPUs, or accept a revised SLA target. |
| root 0034 | Manual verification checklist: TUI panic/SIGTERM/resize recovery, browser checks, long suites on idle machine. |
| CI push | Push branch so GitHub Actions workflows added in step 28 execute remotely. |
| root 0028 | Decide whether to change legacy JWT issuer default (`honba` → `tantra`) and `honba_ticks` file header (code registry + env cleanup already done). |

---

## 4. Remaining Backlog — Relevance Evaluation (2026-12-29)

Every remaining open plan and gap evaluated against the current codebase:

### 4.1 Still Relevant (Conditional / Deferred)

| Item | Why it's deferred | Relevance (2026-12-29) |
|---|---|---|
| data plan 0013; runtime 0067 | Nifty 100 + Midcap 150 5m bars from Dhan (phases 1–2 done; phase 3 waits on Dhan creds in §3), then retire `POST /bars/download` yfinance stopgap | **High** — needed for intraday equity backtests without yfinance. |
| root plan 0026 | DDD crate consolidation (`44 → 21` crates); phases 0, 1, 5.1, 6 done; exec/agent consolidation (phases 2–3) remains | **Medium–High** — reduces build times and fitness allowlist. |
| root plan 0009 | Qullamaggie swing platform (cross-sectional rank, `ADR%(20)`, Breakout/EP/Parabolic, back watchlist) | **Medium–High** — overlaps with `root plan 0035` screener/strategy-builder infrastructure. |
| root plans 0017, 0018 | Track T23 Options Analysis Suite (71-strategy taxonomy, Quantsapp DTOs, AI Options Dossier) | **Medium** — relevant for options desk; zero `tantra-core` edits. |
| root plans 0022, 0023; root 0023 | Deployment modes, release engineering, off-host audit shipping/anchoring | **Medium** — needed when moving from single-machine to hosted/multi-user. |
| agent plan 0019 | Unified ACP protocol across TUI, web, and `tantra ask` (Phases 0–2 + TUI done; `tantra ask` & Ph 4–6 open) | **Medium** — relevant if unifying web/CLI agent transport. |
| agent plan 0012; ui plan 0007 | 14-persona agent desk roster & UI winning-trade flow | **Medium** — design roadmap; aligns with `root plan 0035` if persona-driven. |
| market 0003 | Upstox, Fyers, Angel One WS feeds (Dhan & Zerodha shipped) | **Low–Medium** — build only when another live broker is chosen. |
| market 0013, 0014 | Cloud `object_store` (S3/GCS) & conditional-put `RefStore` | **Low** — needed only for off-machine cloud lakehouse. |
| market 0019 | Populate MCX agri `CommodityClass` from `tantra-data` metadata (port & enum done) | **Low** — needed only for MCX agri trading. |
| market plan 0002 | Phase D: offline empirical edge stats for `PatternAnalyzer` over Lakehouse | **Low–Medium** — Phases A–C already shipped; Phase D waits on full Lakehouse coverage. |
| runtime 0064 | Multi-replica daily-loss & OTR synchronization | **Low** — irrelevant while running single-node SQLite. |
| ledger 0028 | US, UK, JP statutory fee schedules | **Low** — relevant only when trading non-India equities. |
| core 0020; risk 0019; ledger 0030; ffi 0017; ui 0018; examples 0013 | Clean-up leftovers from retired design-review plans (newtype invariants, `RiskLimits::validate`, `ChargeSchedule`/legacy tax removal, `tantra.time`, CLI `--output`/`--offline` gate, example harness retirement) | **Low–Medium** — hygiene/tech-debt; tackle opportunistically per repo. |

### 4.2 Mostly Done / Superseded / Historical (Candidates to Close or Archive)

| Item | Current State vs. Code | Recommendation (2026-12-29) |
|---|---|---|
| root plan 0024 | Phases 0–5 complete; UC1–UC3 replay & UI landed | **Close** once `root 0034` manual verification completes. |
| root plan 0005 | Elephant Edge v4, EE-Club v2, and Mammoth-Footprint shipped | **Close or trim** to only remaining `portfolio.apply_fill` / UI studio items. |
| root plan 0011 | Phases 1–3 (Lakehouse v3) shipped; only Phase 4 legacy fallback removal remains | **Keep only Phase 4** or fold into `tantra-data` cleanup. |
| root plan 0001 | Original 2026-11 Fincept/Quantcepts umbrella plan; superseded by `0024`, `0026`, `0027`, `0035` | **Archive/Retire** — historical umbrella; active items live in specific plans. |
| agent plan 0007 | 2026-11 MCP implementation guide; core tracks shipped, stubs tracked via ports | **Archive/Retire** — treat as architecture reference, not an open plan. |
| ui plan 0002 | Quantcept web UX reference gated on retired `honba-*` migrations | **Archive/Retire** — historical reference only; superseded by `tantra-ui-web` & `agent plan 0019`. |

---

## 5. Verification of this plan

`python3 scripts/check_backlog.py` fails when an open gap or plan is missing from this file, when this file names one that is closed, or when an index links to a missing document.
