# 0038 — Programmable Quantitative Research Workbench, Living Data/Index Plane, Dynamic UI & Open Broker Execution Architecture

**Status**: Ready for Implementation (2027-01-01; Priority Roadmap)  
**Target Scope**: Platform-wide (`root` + `tantra-core`, `tantra-ledger`, `tantra-exec`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`, `tantra-ui-web`, `tantra-data`, `tantra-adapters`)  
**Complements & Re-Anchors**: [`0037`](./0037-systematic-categorized-api-architecture.md) (supplies typed `/api/v2` wire & L2 broker ACL primitives; `0038` re-anchors L0–L6 product architecture from a static SaaS trading terminal to a **scriptable, data-fresh research workbench capable of executing orders across user-connected brokers**)

---

## 0. Executive Summary & Architectural Premise

### 0.1 Core Identity Shift: Research Tool First, Broker Execution as an Auditable Sink

`tantra-labs` is **not** a multi-tenant B2C SaaS brokerage clone with fixed pages and preset dropdowns. Its true architectural identity is a **local-first / self-hosted, programmable quantitative & portfolio research platform** that *also* routes validated research outputs (rebalance baskets, market-dip tranches, factor rotations, tactical trades) into real broker accounts through SEBI-compliant risk and audit gates.

A critical audit of the codebase as of `2027-01-01` revealed a **split-brain** between Tantra's Python/Rust quant core (`tantra-core`, `tantra-ledger`, `tantra-ffi`, `tantra-data`, `tantra-strategies`) and its runtime/web surface (`tantra-runtime`, `tantra-ui-web`):

1. **Static SaaS UI & Fake Scripting Theater**: `tantra-ui-web` carries B2C SaaS boilerplate (`Settings → Billing / Plans & credits / Usage`, checkout phone-number stubs, `/support`), hardcodes strategies into frontend TypeScript arrays (`src/lib/portfolio-strategies.ts` where only 1 of 4 entries is runnable; `src/lib/strategy-registry.ts`), and ships mock `setTimeout` editors (`PythonEditorPanel.tsx` prints hardcoded `₹2,450.00` fills; `PineEditorPanel.tsx` logs a no-op string). User-written Python scripts cannot extend the web app, screener, or portfolio rebalancer.
2. **Stale Time-Series Data & Misleading Timestamps**: `tantra serve` freezes `CatalogBars`, `IndexMembershipProjectionReader`, and `LiveQuoteStore` fallbacks **once at process startup** (`state.rs:1388-1406`). With no scheduled/startup EOD or intraday delta catch-up, `POST /portfolios/{id}/rebalance` silently prices off 2–7 day old Parquet closes, strips `ts_event`, and `PortfolioStrategyTab.tsx:326` stamps today's `istDateIso()` over stale prices.
3. **Missing & Un-Syncable NSE Strategy Indices (`niftyindices.com`)**: `tantra-data` (`ingest_reference.py`) only parses manually downloaded local CSVs without calling `carry_forward_memberships` (`index_membership_projection.py:86`). Only 4 static snapshots (`2026-12-24`) exist on disk (with stale `TATAMOTORS` breaking `index:nifty50` scans), the entire NSE Strategy Indices family (`https://www.niftyindices.com/indices/equity/strategy-indices`) is absent, and `/api/v2/universes` is `GET`-only.
4. **Market-Blind Calendar Investing**: `EqualWeightLotSipRebalancer` and `SipRebalancer` deploy 100% of cash on blind calendar intervals (`1w`/`1m`/`3m`), completely ignoring market drawdowns, `INDIAVIX` spikes, RSI/DMA pullbacks, and dry-powder tactical deployment on red market days.
5. **Closed Broker Onboarding & Zero External Portfolio Import**: Broker credentials require server restarts and OS env vars (`Settings → Connectors` is `"Not available yet"`), non-compiled brokers have no UI/plugin onboarding path, and portfolios can only be entered stock-by-stock by hand—with zero live broker holdings sync, CDSL/NSDL CAS import, or broker tradebook FIFO tax-lot reconstruction.

### 0.2 Architectural Goal: Four Composable Planes (`L6 → L0` DAG Preserved)

Instead of bolting isolated features onto static React pages, Tantra is reorganized around **four composable planes**:

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│ PLANE 4 — DYNAMIC SCHEMA & ARTIFACT WORKBENCH (L5 tantra-ui-web, tantra-ui CLI/TUI)     │
│ • Zero hardcoded TS strategy arrays; zero SaaS Billing/Plans deadweight; zero fake runs │
│ • Server-driven ExtensionFormRenderer (JSON Schema -> controls) & ArtifactRenderer      │
│   (DataGridBlock | ChartOverlayBlock | MetricStripBlock | ActionProposalBlock)          │
│ • Live Python Lab, Universe Manager, Dip Deployment Studio, Broker Vault & Import UI    │
└──────────────────────────────────────────┬──────────────────────────────────────────────┘
                                           │ /api/v2 (Typed OpenAPI + Provenance + /acp)
┌──────────────────────────────────────────▼──────────────────────────────────────────────┐
│ PLANE 2 — PROGRAMMABLE RESEARCH & CAPITAL DEPLOYMENT ENGINE (L3 runtime ↔ L4/L6 Python) │
│ • Supervised Python ResearchWorker over Arrow PyCapsule IPC (@tantra.extension SDK)     │
│ • Orthogonal Portfolio Engine: WeightingModel (what to hold) × CapitalDeploymentPolicy  │
│   (calendar base + drawdown tiers, RSI/DMA/VIX dip triggers, dry-powder reserve, caps)  │
│ • Emits pure Decimal Artifacts, OverlayScenes & OrderBasketProposals (untrusted inputs) │
└───────────────────┬──────────────────────────────────────────────────┬──────────────────┘
                    │ Reads PIT Data & Fresh Marks                     │ Validated Proposals
┌───────────────────▼──────────────────────────┐   ┌───────────────────▼──────────────────┐
│ PLANE 1 — LIVING DATA & PIT INDEX PLANE      │   │ PLANE 3 — OPEN BROKER VAULT, IMPORT  │
│ (L6 tantra-data → L2 market → L3 runtime)    │   │ & EXECUTION SINK (L0–L2–L3–L6)       │
│ • NiftyIndicesProvider: Broad, Sector,       │   │ • Write-only Argon2id+AES-GCM        │
│   Thematic & ALL Strategy Indices + PIT      │   │   CredentialVault + dynamic schemas  │
│   carry_forward_memberships + ISIN checks    │   │ • Rust L2 ACLs + OpenAlgo Universal  │
│ • POST /universes/{sync,import} (CSV/URL/Py) │   │   Gateway + Risk-Gated Python Plugins│
│ • DataFreshnessDaemon (startup + post-close  │   │ • PortfolioImportPort: Live Broker   │
│   + intraday catch-up) & hot manifest reload │   │   Sync + CDSL/NSDL CAS + Tradebook   │
│ • FreshnessPolicy gate on rebalance/studies  │   │   CSV -> dated FIFO tax lots         │
│                                              │   │ • Single RiskEngine + Approval + WAL │
└──────────────────────────────────────────────┘   └──────────────────────────────────────┘
```

---

## 1. Context & Coordinated Gaps Covered

| Order | Tier / Repo | Gap | Summary |
|---|---|---|---|
| 0 | Root `tantra-labs` | [`0037`](../gaps/0037-static-saas-ui-stale-data-and-closed-broker-onboarding.md) | Cross-repo tracker: static SaaS UI & fake editors, startup-frozen stale data, missing `niftyindices.com` strategy indices, calendar-blind SIPs, env-only broker keys, and missing portfolio import |
| 1 | L0 `tantra-core` | [`0026`](../../tantra-core/docs/gaps/0026-research-extension-dip-deployment-vault-and-import-contracts.md) | Pure `Decimal` kernel contracts: `FreshnessPolicy`, `CapitalDeploymentPolicy`/`DipTriggerSpec`, `ExtensionManifest`/`ArtifactBlock`, `BrokerCredentialSchema`/`CredentialVault`, and `PortfolioImportPreview`/`ImportedTaxLot` |
| 2 | L6 `tantra-data` | [`0044`](../../tantra-data/docs/gaps/0044-niftyindices-strategy-catalog-pit-sync-and-cas-csv-importers.md) | `NiftyIndicesProvider` (`niftyindices.com` Strategy/Broad/Sector/Thematic catalog + PIT `carry_forward_memberships` + ISIN validation), incremental EOD/intraday catch-up CLI/service, and CDSL/NSDL CAS + broker CSV/XLSX holdings/tradebook parsers |
| 3 | L1 `tantra-ledger` | [`0034`](../../tantra-ledger/docs/gaps/0034-dip-deployment-allocator-and-dated-fifo-lot-import.md) | Zero-I/O `evaluate_capital_deployment` (drawdown tiers, dry-powder reserve, cooldowns, tranche multipliers) decoupled from cross-sectional `WeightingModel`, plus dated FIFO tax-lot import & reconciliation |
| 4 | L2 `tantra-exec` | [`0023`](../../tantra-exec/docs/gaps/0023-encrypted-credential-vault-and-openalgo-universal-gateway.md) | Encrypted-at-rest `FileCredentialVault` (`argon2` + `aes-gcm` + `SecretString` zeroization), `BrokerCredentialSchema` catalog, and `tantra-exec-openalgo` universal broker REST/WS execution & holdings ACL |
| 5 | L3 `tantra-runtime` | [`0082`](../../tantra-runtime/docs/gaps/0082-hot-lakehouse-reload-freshness-daemon-and-writable-universes.md) | `LakehouseHotReloader` (`refs/heads/main` watcher), NSE-calendar `DataFreshnessDaemon`, `FreshnessPolicy` enforcement + `mark_as_of` on `POST /portfolios/{id}/rebalance`, and `POST /api/v2/universes/{sync,import}` |
| 6 | L3 `tantra-runtime` | [`0083`](../../tantra-runtime/docs/gaps/0083-research-extension-worker-dip-proposals-vault-and-portfolio-import.md) | Supervised Python `ResearchWorker` + `/api/v2/extensions/*`, dip-aware backtest/rebalance & daily dip-alert `OrderBasketProposal` pipeline, write-only `/api/v2/brokers/{id}/credentials`, and `POST /api/v2/portfolios/{id}/import/{preview,commit}` |
| 7 | L4 `tantra-ffi` | [`0020`](../../tantra-ffi/docs/gaps/0020-python-extension-decorator-sdk-and-artifact-bridge.md) | `@tantra.extension` Python SDK exporting JSON-Schema parameter manifests and typed `Decimal` `ArtifactBlock` / `OverlayScene` / `OrderBasketProposal` results over Arrow `PyCapsule` IPC |
| 8 | L6 `tantra-adapters` | [`0023`](../../tantra-adapters/docs/gaps/0023-credential-schema-and-holdings-sync-for-community-plugins.md) | Declarative `BrokerCredentialSchema`, read-only `fetch_holdings`/`fetch_positions`, and risk-gated execution hookup for Python `CommunityBrokerPlugin` connectors (`Fyers`, `Kotak Neo`, `IIFL`, `Shoonya`, `Groww`) |
| 9 | L5 `tantra-ui-web` | [`0098`](../../tantra-ui-web/docs/gaps/0098-dynamic-schema-artifact-workbench-real-python-lab-and-desaas.md) | Remove SaaS bloat (`Billing`/`Plans`/`Usage`), delete hardcoded TS strategy registries & fake `setTimeout` editors, build `ExtensionFormRenderer` + universal `ArtifactRenderer` + live `PythonEditorPanel`, and honor server `mark_as_of`/`Provenance` |
| 10 | L5 `tantra-ui-web` | [`0099`](../../tantra-ui-web/docs/gaps/0099-universe-manager-dip-deployment-connectors-vault-and-portfolio-import-ux.md) | Universe Sync/Import drawer (`niftyindices.com` strategy indices + custom CSV/URL), Dip-Deployment Studio & actionable proposal cards, schema-driven `Settings → Brokers & Data Sources` vault UI, and Multi-Broker + CAS/CSV Portfolio Import wizard |
| 11 | L5 `tantra-ui` | [`0021`](../../tantra-ui/docs/gaps/0021-cli-tui-universe-sync-script-runner-broker-vault-and-portfolio-import.md) | CLI & TUI research parity: `tantra universe sync|import`, `tantra script run|list`, `tantra broker connect|list|test`, and `tantra portfolio import --broker|--cas|--csv` |

---

## 2. Detailed Architecture Specifications Across the Four Planes

### 2.1 Plane 1 — Living Data & Point-in-Time Index Plane (`tantra-core`, `tantra-data`, `tantra-runtime`)

1. **Declarative `niftyindices.com` Catalog & PIT Universe Pipeline (`tantra-data` `0044`)**:
   - Ship `configs/nifty_indices_catalog.toml` + `NiftyIndicesProvider` covering all four NSE index families on `niftyindices.com`:
     - **Strategy / Factor Indices** (`https://www.niftyindices.com/indices/equity/strategy-indices`): `nifty_alpha50`, `nifty200_alpha30`, `nifty100_alpha30`, `nifty_alpha_lowvol30`, `nifty_quality_lowvol30`, `nifty_alpha_quality_lowvol30`, `nifty_alpha_quality_value_lowvol30`, `nifty200_momentum30`, `nifty500_momentum50`, `nifty_midcap150_momentum50`, `nifty500_multicap_momentum_quality50`, `nifty100_quality30`, `nifty200_quality30`, `nifty_midcap150_quality50`, `nifty100_lowvol30`, `nifty50_value20`, `nifty200_value30`, `nifty500_value50`, `nifty_dividend_opps50`, `nifty_high_beta50`.
     - **Broad, Sectoral & Thematic Indices**: `nifty50`, `nifty_next50`, `nifty100`, `nifty200`, `nifty500`, `niftymidcap150`, `niftysmallcap250`, `nifty_microcap250`, `nifty_bank`, `nifty_it`, `nifty_pharma`, `nifty_auto`, `nifty_fmcg`, `nifty_metal`, `nifty_energy`, `nifty_pse`, `nifty_cpse`, `nifty_india_defence`, `nifty_india_manufacturing`, etc.
   - Fetch constituent CSVs (`IndexConstituent/ind_nifty...list.csv`) with NSE `/api/equity-stockIndices` fallback where published, resolve every row through `reference/aliases` + `instrument_master` by **ISIN first** (catching corporate-action renames/demergers such as `TATAMOTORS` before committing), and merge via `carry_forward_memberships` so departed constituents close cleanly with `to_date = as_of` instead of corrupting historical PIT backtests or failing live scans.
   - Expose **writable universe endpoints** in `tantra-runtime` (`0082`):
     - `POST /api/v2/universes/sync` (sync selected or all cataloged indices, commit to Lakehouse v3, and hot-swap `state.universes`),
     - `POST /api/v2/universes/import` (register or update a user-defined PIT universe from uploaded CSV, remote CSV URL, explicit symbol/weight table, or saved screener/script output).

2. **Hot-Reloading Lakehouse & Autonomous Freshness Daemon (`tantra-runtime` `0082`)**:
   - **Zero-Restart Manifest Reload (`LakehouseHotReloader`)**: Replace `AppState`'s static `CatalogBars` / `IndexMembershipProjectionReader` fields with `arc_swap::ArcSwap` (or `tokio::sync::RwLock` snapshot pointer) watching `refs/heads/main`. Whenever `DataFreshnessDaemon`, `POST /universes/sync`, `POST /bars/backfill`, or an external `tantra-data` CLI advances `refs/heads/main`, `tantra serve` atomically swaps in the new commit and refreshes `LiveQuoteStore` fallback quotes.
   - **NSE-Calendar-Aware `DataFreshnessDaemon`**:
     - On `tantra serve` startup and on post-market cron (`16:10` & `18:30 IST` on NSE trading days), inspect `max(trade_date)` across held portfolio constituents + active subscribed universes against `last_completed_nse_session(clock)`.
     - Automatically run incremental delta ingestion (NSE daily Bhavcopy + corporate actions, or connected broker historical API for intraday/daily bars; during continuous market hours `09:15–15:30 IST`, refresh delayed L1 quotes via connected broker quote batch or NSE `equity-stockIndices` when no live WS stream is active).
   - **Fail-Closed `FreshnessPolicy` on Valuation & Rebalance (`tantra-core` `0026`, `tantra-runtime` `0082`)**:
     - Every mark in `PortfolioSummaryResponse` and `PortfolioRebalanceResponse` carries `mark_as_of: DateTime<Utc>`, `session_lag_days: u32`, and `provenance: Provenance`.
     - `PortfolioRebalanceRequest` adds `freshness_policy: FreshnessPolicy` (default `RequireLatestSession { max_lag_sessions: 0 }` after market close / live session, with explicit opt-in `AllowStale { max_lag_sessions }` for offline research). If marks are 2–3 days stale and live refresh fails, `POST /portfolios/{id}/rebalance` returns `409 Conflict` (`reason: "stale_market_data"`, listing lagging instruments + `oldest_mark_as_of`) rather than silently pricing trades off stale closes.

---

### 2.2 Plane 2 — Programmable Research, Dip-Aware Investing & Python Extension Host (`tantra-core`, `tantra-ledger`, `tantra-runtime`, `tantra-ffi`)

1. **Decoupling *Capital Deployment (`When & How Much`)* from *Cross-Sectional Allocation (`What to Own`)* (`tantra-core` `0026`, `tantra-ledger` `0034`, `tantra-runtime` `0083`)**:
   - Refactor portfolio construction from a monolithic calendar rebalancer into two orthogonal, composable policies (both pure `Decimal`, zero-I/O in `tantra-ledger`):
     - **`CapitalDeploymentPolicy` (Timing & Cash Reserve Engine)**:
       - `CalendarSip { period, base_amount }` — baseline periodic contribution (can allocate `reserve_fraction` into a `DryPowderReserve` tracked in cash or a designated liquid instrument such as `NSE:LIQUIDBEES`).
       - `DrawdownTiers` — ordered list of `DipTriggerSpec { metric, threshold_pct, tranche_multiplier_or_pct_reserve, cooldown_sessions, min_incremental_drop_pct }` evaluated over:
         - Benchmark or universe peak-to-trough drawdown (e.g., Nifty / Alpha-30 down `-3% → 1×`, `-6% → 2×`, `-10% → 3×` tranche from dry powder or opportunistic cash),
         - Regime & volatility triggers (`INDIAVIX` level / `%` surge, benchmark `RSI(14) <= threshold`, `%` distance below `50-DMA` or `200-DMA`, breadth `%` of universe above `50-DMA`),
         - Budget safety rails (`max_deployment_per_month`, `min_cash_floor`).
       - Supports three research/live modes out of the box: **Pure Calendar SIP**, **Pure Dip-Triggered Deployment**, and **Hybrid Base SIP + Opportunistic Dip Tranches**.
     - **`WeightingModel` (Cross-Sectional Sizing)**:
       - `EqualWeightLotPool`, `IndexConstituentWeight`, `FactorRankTopN` (momentum / low-vol / quality / dip-pullback tilt within uptrending leaders), `TargetWeights`, or **any user Python `@tantra.extension(kind="allocator")`**.
   - **Backtest Attribution & Live Dip Proposals**:
     - `/api/v2/backtests` compares a portfolio strategy against its pure-calendar baseline on identical cash inflows, reporting `XIRR`, time-weighted `CAGR`, `MaxDD`, `dip_tranches_fired`, `avg_entry_drawdown_pct`, and `cash_drag_vs_dip_alpha_bps`.
     - In live/daily research mode, `tantra serve` evaluates active `CapitalDeploymentPolicy` rules against current marks/bars and emits an actionable **`ActionProposalBlock` (`DipDeploymentProposal`)** via `/api/v2/alerts` and `/api/v2/acp` whenever a down-market trigger fires—pre-computed with whole-share quantities, `IndiaFeeSchedule` + DP charges, and 1-click broker staging.

2. **First-Class Python Script & Extension Worker (`tantra-ffi` `0020`, `tantra-runtime` `0083`)**:
   - Ship a supervised, bounded Python worker pool (`ResearchWorker`, resource-capped, timeout-enforced, zero raw broker credentials in worker env) communicating with `tantra-runtime` over local IPC + zero-copy Arrow C-Stream / IPC frames:
     - Researchers author scripts in `~/.config/tantra/extensions/*.py`, `<workspace>/scripts/*.py`, or interactively in the UI's **Python Lab** using `@tantra.extension(kind="screener" | "study" | "allocator" | "deployment_policy" | "strategy")`.
     - Decorator introspection automatically exports typed `ExtensionManifest` JSON Schemas (`parameters`, `supported_universes`, `outputs`) to `GET /api/v2/extensions`.
     - Execution endpoints (`POST /api/v2/extensions/{id}/run`, `POST /api/v2/workbench/eval` for ad-hoc Python Lab runs when local scripting is enabled by operator config) return structured `ArtifactBlock`s (`DataGridBlock`, `ChartOverlayBlock` wrapping `OverlayScene`, `MetricStripBlock`, `ActionProposalBlock`) plus captured `stdout`/diagnostics.
     - **Hard Safety Boundary**: Python scripts are **pure research & proposal generators**. Any `OrderBasketProposal` or `Decision` emitted by a script enters Rust as untrusted advisory data, is costed by `tantra-ledger`, and must pass `SharedRiskEngine` + `ApprovalQueue` (when `semi_auto`) + `AuditSink` before reaching any broker API.

---

### 2.3 Plane 3 — Open Broker Credential Vault, Multi-Source Portfolio Import & Order Execution Sink (`tantra-core`, `tantra-exec`, `tantra-runtime`, `tantra-adapters`, `tantra-data`)

1. **Encrypted `CredentialVault` & Dynamic `BrokerCredentialSchema` (`tantra-core` `0026`, `tantra-exec` `0023`, `tantra-runtime` `0083`)**:
   - Implement `FileCredentialVault` in `tantra-exec-auth` encrypted at rest with audited RustCrypto (`argon2` Argon2id KDF + `aes-gcm` AES-256-GCM + `zeroize` `SecretString`, unlocked via operator master key file / OS keyring / passphrase), scoped strictly per `(Caller, broker_id, account_id)`.
   - Precedence order: `TANTRA_{BROKER}_{FIELD}_FILE` > `TANTRA_{BROKER}_{FIELD}` > `CredentialVault` (preserving deterministic headless deployments while unlocking zero-restart UI/CLI credential onboarding).
   - **Write-Only Secret API**:
     - `GET /api/v2/brokers` returns every registered connector's `BrokerCredentialSchema` (typed fields, help links, OAuth callback URL / TOTP / static-IP requirements, `BrokerCapabilities` flags for `read_holdings`, `live_orders`, `gtt`, `margins`, `ws_quotes`, `historical_bars`) and current masked status (`configured: bool`, `fingerprint`, `SessionHealth`).
     - `PUT /api/v2/brokers/{broker}/credentials` validates & encrypts credentials (never logging or echoing secret fields); `POST /api/v2/brokers/{broker}/test` verifies auth & read-only connectivity; `DELETE /api/v2/brokers/{broker}/credentials` wipes and revokes the session.

2. **Three-Tier Pluggable Broker Connectivity (Without Recompiling Rust for Every Broker) (`tantra-exec` `0023`, `tantra-adapters` `0023`)**:
   - **Tier A — First-Party Rust L2 ACLs**: DhanHQ v2, Zerodha Kite v3, AngelOne SmartAPI v2, Upstox v2 (`root plan 0037` / `exec plan 0006`).
   - **Tier B — `tantra-exec-openalgo` Universal Broker Gateway**: First-party Rust `BrokerExecutor` + holdings/margin/quote client targeting the standard OpenAlgo v1 REST/WS protocol (`host_url` + `apikey`). Connecting an OpenAlgo instance in `Settings → Brokers` immediately unlocks 20+ Indian retail brokers (Shoonya, Flattrade, Kotak Neo, Fyers, IIFL, AliceBlue, Motilal Oswal, 5paisa, etc.) behind Tantra's local `RiskEngine` and hash-chained `AuditSink`.
   - **Tier C — Risk-Gated Python `CommunityBrokerPlugin` SDK**: Custom or `tantra-adapters` Python broker plugins declare `credential_schema()` + `fetch_holdings()` / `place_order()` and execute *exclusively* behind Rust's `RiskGatedExecutor` + `FreezeLimitSlicer` + `AuditSink` wrapper (`ffi 0019` / `adapters 0023`), closing the un-audited L6 bypass in `root gap 0036`.

3. **Multi-Broker & Statement Portfolio + FIFO Tax-Lot Import (`tantra-data` `0044`, `tantra-ledger` `0034`, `tantra-runtime` `0083`)**:
   - Add `POST /api/v2/portfolios/{id}/import/preview` and `POST /api/v2/portfolios/{id}/import/commit` supporting three import sources into named `account` slices of a `PortfolioDocument` (so one research portfolio can aggregate Zerodha + Dhan + Groww holdings or isolate per-broker books):
     1. **`source: "broker_api"`**: Live read-only pull (`fetch_holdings` + `fetch_positions` + cash balance) from any configured connector (`dhan`, `zerodha`, `angelone`, `upstox`, `openalgo:*`, `plugin:*`).
     2. **`source: "cas_statement"`**: Parser for **CDSL / NSDL Consolidated Account Statement (CAS)** CSV/JSON/text exports—keyed by ISIN, covering all Demat equities and ETFs across every Indian depository participant with **zero broker API keys required**.
     3. **`source: "broker_csv"`**: Dedicated holdings + historical tradebook CSV/XLSX parsers for **Zerodha Console, Dhan, Groww, AngelOne, Upstox, and generic ISIN/Symbol CSVs**.
   - **ISIN-First Canonical Resolution & Dated FIFO Tax Lots**:
     - Map every imported row via `ISIN -> reference/aliases & broker_symbol_xref -> canonical EXCHANGE:SYMBOL`, flagging corporate-action splits/mergers/renames and unmapped ISINs in the dry-run `PortfolioImportPreview` diff before mutation.
     - When a tradebook export is supplied, reconstruct **exact acquisition-dated `TaxLot`s** in `tantra-ledger` (matching open holding quantities via FIFO) so STCG vs. LTCG holding periods, FY capital-gains reports, and tax-aware rebalance previews are exact immediately after import.

4. **Research-to-Broker Execution Bridge**:
   - Every actionable research artifact (Portfolio Rebalance plan, Dip-Deployment proposal, Python script output, Screener basket, Options structure) emits a canonical `OrderBasketProposal` (`BUY`-before-`SELL` margin ordering where required, or `SELL`-before-`BUY` cash-freeing delivery equity ordering).
   - The researcher chooses target destination: **Paper Simulation**, **Stage to Approval Queue (`semi_auto` with live broker margin + `IndiaFeeSchedule`/DP fee check)**, or **Execute via Connected Broker (`live`)**.

---

### 2.4 Plane 4 — Dynamic, Schema- & Artifact-Driven Research UI (`tantra-ui-web`, `tantra-ui`)

1. **Eliminate Static SaaS App Architecture (`tantra-ui-web` `0098`)**:
   - Remove SaaS placeholder sections from `SettingsModal.tsx` (`Billing`, `Plans & credits`, `Usage`, fake guest checkout phone card) and retire `/support` placeholder chrome in favor of a clean self-hosted **Research Workbench Settings** modal (`General`, `Appearance`, `Runtime & Security`, `Brokers & Data Sources`, `Python & Extensions`, `Risk Profiles`, `Assistant Memory`).
   - Delete frontend-hardcoded strategy/parameter registries (`src/lib/portfolio-strategies.ts`, `src/lib/strategy-registry.ts`) and delete all fake `setTimeout` execution stubs in `PythonEditorPanel.tsx` and `PineEditorPanel.tsx`.
   - Remove client-side `istDateIso()` overrides on rebalance/valuation results; render honest `Provenance` + `mark_as_of` + `session_lag_days` badges everywhere (with 1-click **Sync Latest Data** when stale).

2. **Server-Driven `ExtensionFormRenderer` & Universal `ArtifactRenderer` (`tantra-ui-web` `0098`)**:
   - **`ExtensionFormRenderer`**: Renders controls for *any* backend Rust or user Python extension (`screener`, `allocator`, `deployment_policy`, `strategy`, `study`) from `/api/v2/extensions` JSON Schemas—supporting instrument/universe pickers, date/horizon selectors, `Decimal` inputs, drawdown-tier editors, and presets without frontend code changes.
   - **`ArtifactRenderer`**: Renders `DataGridBlock` (sortable `Decimal` columns, symbol-bus click binding, "Save as Universe / Watchlist / Stage Basket"), `ChartOverlayBlock` (pushes `OverlayScene` bands, regime shading, and dip/fill markers directly onto WASM `ChartCanvas`), `MetricStripBlock` (Calendar-SIP vs Dip-SIP side-by-side attribution), and `ActionProposalBlock` (rebalance/dip basket diff + broker selector + margin/fee/tax preview + Stage/Execute button).
   - **Live `PythonEditorPanel` ("Python Lab")**: Executes real scripts against `/api/v2/workbench/eval` / `ResearchWorker`, renders live `ArtifactBlock` tabs beside the editor, stages Copilot (`/acp`) code diffs, and offers 1-click **Save as Reusable Extension**.

3. **End-to-End Research Workflows in Web & CLI/TUI (`tantra-ui-web` `0099`, `tantra-ui` `0021`)**:
   - **Universe Manager**: Browse all `niftyindices.com` Broad, Sectoral, Thematic, and Strategy Indices with constituent weights, `as_of` date, and PIT history; 1-click **Sync from NSE / NiftyIndices** or **Import Custom CSV / URL**.
   - **Portfolio Allocator & Dip-Deployment Studio**: Compose any `Universe` × `WeightingModel` (Equal-Weight, Index-Weight, Momentum/Quality Factor, or Python Script) × `CapitalDeploymentPolicy` (Calendar SIP + Drawdown/VIX/RSI Dip Multipliers + Dry-Powder Reserve), compare backtest `XIRR`/drawdown vs. plain calendar SIP, and preview/stage live rebalance or dip-buy baskets.
   - **Brokers & Portfolio Import Wizard**: Schema-driven API key vault forms in `Settings → Brokers & Data Sources` (Dhan, Zerodha, AngelOne, Upstox, OpenAlgo Gateway, Community Python Plugins) + 3-step **Import Portfolio** modal (**Connect Broker API** | **Upload CDSL/NSDL CAS** | **Upload Broker Holdings + Tradebook CSV**) with ISIN mapping & FIFO tax-lot preview.

---

## 3. Prioritized Bottom-Up Execution Order (`L0 → L6`)

Per operator priority (**Track R1 → Track R2 → Track R3**, coordinated with `root plan 0037` so L4–L5 UI/SDK work builds the dynamic workbench directly):

1. **Wave R1 — Living Data, `niftyindices.com` Strategy Indices & Dip-Aware Capital Deployment (`Priority 1`)**:
   - `tantra-core` `0026` (freshness & deployment kernel types) → `tantra-data` `0044` (`NiftyIndicesProvider` strategy-indices catalog + PIT `carry_forward_memberships` + EOD/intraday catch-up) → `tantra-ledger` `0034` (`evaluate_capital_deployment` drawdown/dip engine) → `tantra-runtime` `0082` (`LakehouseHotReloader`, `DataFreshnessDaemon`, `FreshnessPolicy` rebalance gate, `POST /universes/{sync,import}`).
2. **Wave R2 — Broker Credential Vault, Multi-Broker/CAS/CSV Portfolio Import & Open Order Execution**:
   - `tantra-exec` `0023` (encrypted `FileCredentialVault`, `BrokerCredentialSchema`, `tantra-exec-openalgo`) + `tantra-data` `0044` (CAS & broker CSV/tradebook parsers) + `tantra-ledger` `0034` (dated FIFO lot import) → `tantra-adapters` `0023` (community plugin schemas & holdings sync) → `tantra-runtime` `0083` (vault `/brokers/*` & `/portfolios/{id}/import/*` routes + research-to-broker `OrderBasketProposal` staging).
3. **Wave R3 — Supervised Python Script Host & Dynamic Schema/Artifact UI (De-SaaS)**:
   - `tantra-ffi` `0020` (`@tantra.extension` Arrow IPC SDK) + `tantra-runtime` `0083` (`ResearchWorker` & `/api/v2/extensions/*`) → `tantra-ui-web` `0098`, `0099` (delete hardcoded TS registries, fake editors & SaaS bloat; ship `ExtensionFormRenderer`, `ArtifactRenderer`, live Python Lab, Universe Manager, Dip Studio, Broker Vault & Portfolio Import Wizard) + `tantra-ui` `0021` (CLI/TUI parity).

---

## 4. Non-Negotiable Invariants & Verification Gates

- **DAG & Zero-I/O Domain Purity**: Dependencies flow strictly `L6 → L0`. `tantra-core` and `tantra-ledger` remain 100% zero-I/O, zero-clock, and zero-float (`Decimal` only).
- **Untrusted Scripts & AI**: Python extensions, `OpenAlgo` responses, and `/acp` proposals never bypass `SharedRiskEngine`, SEBI `AlgoId` tagging, `IndiaFeeSchedule` accounting, or `tantra-exec-audit`.
- **Zero Echoed Secrets & Zero Fake Data**: `CredentialVault` endpoints never return raw secret strings; `PythonEditorPanel`/`PineEditorPanel` and charts never emit fabricated fills or bars; stale marks fail closed under `FreshnessPolicy` rather than spoofing today's date.
- **Verification**: `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make prod` (one workspace at a time), `ruff check . && mypy --strict && pytest -v`, `npx tsc --noEmit && npm run lint && npx vitest run && npm run build`, `python3 scripts/check_openapi_drift.py`, and `python3 scripts/check_backlog.py`.
