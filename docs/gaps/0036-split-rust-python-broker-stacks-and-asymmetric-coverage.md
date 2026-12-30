# 0036 — Split Rust vs Python broker stacks, missing `tantra-exec-dhan` / `tantra-market-angelone`, and un-audited L6 order paths

**Status**: open (2026-12-30)  
**Plan**: root [`0037`](../plans/0037-systematic-categorized-api-architecture.md)  
**Provider Repos**: `tantra-core`, `tantra-exec`, `tantra-market`, `tantra-data`, `tantra-ffi`, `tantra-adapters`

## What's stubbed or hardcoded

1. **Asymmetric L2 Rust Broker Matrix**:
   - **Dhan** (selected as primary live broker in `runtime 0053`) has `tantra-market-dhan` WS feed, **zero `tantra-exec-dhan` execution/auth crate**, and **zero `tantra-data` scrip-master or intraday/expired-options provider**.
   - **AngelOne & Upstox** have `tantra-exec-{angelone,upstox}` (with broken AngelOne `getRMS` array cast, hardcoded loopback IP/MAC headers, and Upstox `modify_order` wiping `trigger_price`) but **zero `tantra-market-{angelone,upstox}` WS feeds** (`market 0003`).
   - **Zerodha** has both `tantra-exec-zerodha` and `tantra-market-zerodha`, **but** inbound `KITE_EXCHANGE` (`tantra-exec-zerodha/src/mapping.rs:80-97`) omits `"NFO"` and `"CDS"`, rewriting all inbound F&O/currency orders, positions, and fills to `Exchange::Nse`.
2. **Duplicated, Un-Audited Python L6 Broker Stack (`tantra-adapters`)**:
   - `tantra-adapters` re-implements HTTP transport, rate limiting, TOTP login, idempotency tags, symbol resolution, and 7 broker clients in Python—completely bypassing Rust `RiskEngine`, `ResilientRouter`, `FreezeLimitSlicer`, and `tantra-exec-audit`, and omitting `algo_id` on Python `OrderRequest`.
   - `DhanAdapter`, `AngelOneAdapter`, `ZerodhaAdapter`, and `UpstoxAdapter` in `tantra-adapters` target non-existent or mismatched REST endpoints (`GET /v2/marketfeed/ltp/{token}`, `GET /v2/charts/historical`, Angel `getAllHolding` mapped as available cash margin, JSON instead of form-urlencoded on Kite), while `BrokerWheelAdapter` (`wheel_adapter.py:156,293,332`) fabricates `avg_price = Decimal("1")` and fake L1 quotes.
3. **Missing Cross-Broker Token & Unit Normalization (`broker_symbol_xref`)**:
   - `tantra-data` ingests only NSE/BSE equity CSVs without broker scrip masters, leaving Dhan's 8,642 `NFO` vs `NCO` `securityId` collisions, Zerodha's MCX contract-count (`lot_size=1`) vs units, and AngelOne's `100x`/`10^7` strike scaling unhandled in a single source of truth.

## Why

L2 Rust broker crates (`tantra-exec-*`, `tantra-market-*`) and L6 Python `tantra-adapters` evolved in parallel tracks before `tantra-ffi` decoupled `InprocRuntime` and before DhanHQ v2 was selected for live readiness (`runtime 0053`).

## How to close it

1. Establish **Rust L2 (`tantra-exec` + `tantra-market`) gated by L1 `RiskEngine` and `tantra-exec-audit` as the single live execution & market-data plane**:
   - Build `tantra-exec-dhan` and complete `BrokerExecutor` C1/C4–C7 parity across Dhan v2, Zerodha Kite v3, and AngelOne SmartAPI v2 (`exec 0021, 0022`).
   - Add AngelOne SmartStream v2 & Dhan 20-depth WS feeds and fix `Mode::Quote`/`Oi` packet handling in `tantra-market` (`market 0029, 0030`).
   - Ingest Dhan, Zerodha, AngelOne, and Upstox scrip masters into `tantra-data`'s `broker_symbol_xref` (`core 0025`, `data 0042`).
2. Expose risk-gated Rust broker & feed handles through `tantra-ffi` (`ffi 0019`) and refactor `tantra-adapters` (`adapters 0021, 0022`) to delegate Dhan/Zerodha/AngelOne/Upstox/Paper to Rust while routing any Python-only `CommunityBrokerPlugin` (Fyers/Kotak/IIFL) through Rust `RiskEngine` + `AuditSink`, removing all fake fills/quotes/empties.
