# 0037 — Static SaaS UI hardcoding, startup-frozen stale market/index data, calendar-blind SIPs, and closed broker/portfolio onboarding

**Status**: open (2027-01-01)  
**Plan**: root [`0038`](../plans/0038-research-workbench-dynamic-ui-and-broker-bridge.md)  
**Provider Repos**: `tantra-core`, `tantra-data`, `tantra-ledger`, `tantra-exec`, `tantra-runtime`, `tantra-ffi`, `tantra-adapters`, `tantra-ui-web`, `tantra-ui`

## What's stubbed or hardcoded

1. **Static SaaS Web App & Non-Functional Scripting Panels (`tantra-ui-web`, `tantra-runtime`, `tantra-ffi`)**:
   - `tantra-ui-web` hardcodes strategy definitions and parameter forms in frontend TypeScript (`src/lib/portfolio-strategies.ts:117-343` with only 1 of 4 runnable; `src/lib/strategy-registry.ts:179`), renders B2C SaaS placeholders (`SettingsModal.tsx:58-60,97-115,783-857` for `Billing`, `Plans & credits`, `Usage`, `Connectors`), and fakes script execution via `setTimeout(..., 700)` in `PythonEditorPanel.tsx:236-260` and a no-op log in `PineEditorPanel.tsx:65-73`.
   - `tantra-runtime` (`state.rs:1215`) executes only compiled-in Rust `StrategyRegistry::builtin()` structs; user Python scripts (`tantra`, `tantra_strategies`) cannot dynamically register screeners, allocators, dip policies, or chart overlays into `/api/v2` and the UI.
2. **Startup-Frozen Stale Time-Series & Missing `niftyindices.com` Strategy Indices (`tantra-data`, `tantra-runtime`, `tantra-ui-web`)**:
   - `AppState::from_lakehouse_v3` (`state.rs:1388-1406`) pins `CatalogBars`, `IndexMembershipProjectionReader`, and `LiveQuoteStore` fallback quotes once at `tantra serve` startup with no manifest watcher or EOD/intraday catch-up daemon. `POST /portfolios/{id}/rebalance` (`portfolio.rs:193-210,1040-1105`) silently prices off multi-day-old Parquet bar closes while `PortfolioStrategyTab.tsx:326` stamps today's `istDateIso()` over the result.
   - `tantra-data` (`cli/ingest_reference.py:43-63`) parses only manually downloaded local CSVs without calling `carry_forward_memberships` (`index_membership_projection.py:86`). Only 4 static universes (`2026-12-24`, with stale `TATAMOTORS`) exist on disk; the entire NSE Strategy Indices catalog (`https://www.niftyindices.com/indices/equity/strategy-indices`) is missing and `/api/v2/universes` (`universes.rs`) is read-only (`GET` only).
3. **Calendar-Blind Capital Deployment (`tantra-ledger`, `tantra-runtime`)**:
   - `EqualWeightLotSipRebalancer` (`equal_weight_lot_sip.rs:225-260`) and `PortfolioRebalanceRequest` (`rebalance.rs:19-41`) deploy 100% of cash on fixed calendar intervals (`1w`/`1m`/`3m`), ignoring market drawdowns, `INDIAVIX` spikes, RSI/DMA pullbacks, and dry-powder tactical deployment on market-down days.
4. **Env-Only Broker Credentials & Missing External Portfolio Import (`tantra-exec`, `tantra-runtime`, `tantra-adapters`, `tantra-ui-web`)**:
   - Broker API keys require startup env vars (`TANTRA_{BROKER}_{FIELD}`) with `serve_config.rs:176` restricted to 3 hardcoded brokers, zero UI vault/onboarding (`Settings → Connectors`), and zero universal OpenAlgo or community-plugin bridge.
   - `PortfolioScreen.tsx:86-143` supports only empty symbol seeding + manual 1-by-1 holding entry; there is no live read-only broker holdings sync, CDSL/NSDL CAS import, or broker CSV/tradebook FIFO tax-lot import (`POST /portfolios/{id}/import/*`).

## Why

L3/L5 (`tantra-runtime` + `tantra-ui-web`) evolved as fixed-route trading screens over a startup-static dataset while L4/L6 (`tantra-ffi`, `tantra-data`, `tantra-strategies`, `tantra-adapters`) evolved separately as offline Python scripts and CLI utilities.

## How to close it

Execute root plan [`0038`](../plans/0038-research-workbench-dynamic-ui-and-broker-bridge.md) bottom-up across the four planes (`L0 → L6`):
1. **Plane 1 (`core 0026`, `data 0044`, `runtime 0082`)**: Ship `NiftyIndicesProvider` covering all `niftyindices.com` Strategy/Broad/Sector/Thematic indices with PIT `carry_forward_memberships`, `POST /api/v2/universes/{sync,import}`, `LakehouseHotReloader`, `DataFreshnessDaemon`, and fail-closed `FreshnessPolicy` + `mark_as_of` on rebalance/valuations.
2. **Plane 2 (`core 0026`, `ledger 0034`, `ffi 0020`, `runtime 0083`)**: Decouple `WeightingModel` from drawdown/regime-aware `CapitalDeploymentPolicy` (`DipTriggerSpec`, dry-powder reserve, cooldowns, Calendar-vs-Dip backtest attribution & live dip proposals), and host user `@tantra.extension` Python scripts in a supervised `ResearchWorker` over Arrow IPC.
3. **Plane 3 (`exec 0023`, `adapters 0023`, `data 0044`, `ledger 0034`, `runtime 0083`)**: Add write-only encrypted `FileCredentialVault` + dynamic `BrokerCredentialSchema` endpoints, `tantra-exec-openalgo` + risk-gated Python community plugins, and ISIN-mapped `PortfolioImportPort` (live broker sync + CDSL/NSDL CAS + broker holdings/tradebook CSV -> dated FIFO tax lots).
4. **Plane 4 (`ui-web 0098, 0099`, `ui 0021`)**: Purge SaaS bloat, fake editors, and hardcoded TS strategy arrays; ship server-driven `ExtensionFormRenderer`, universal `ArtifactRenderer`, live Python Lab, Universe Manager, Dip Studio, Broker Vault UI, and Portfolio Import Wizard (plus CLI/TUI parity).
