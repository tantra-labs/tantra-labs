# 0026 — DDD Architecture & Crate Consolidation Plan (Thinkorswim + StockSharp Synthesis)

**Status**: In Progress — Phases 0 & 1 complete (2026-12-09)
**Created**: 2026-12-05
**Target Scope**: All 9 Rust workspaces (`tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market`, `tantra-exec`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`), plus cross-layer interoperability contracts with `tantra-ui-web` and Python (`tantra-strategies`, `tantra-adapters`, `tantra-data`, `tantra-examples`, `tantra-docs`)
**Supersedes / Extends**: Extends [`docs/design/0001-crate-topology-audit-and-target.md`](../design/0001-crate-topology-audit-and-target.md) (§4.2) and Plan `0025` (`72 → 44` crates) with a structural DDD consolidation from **`44 → 21` Rust crates**.

---

## 0. Executive Summary & Objective

Plan `0025` (`2026-12-02`) trimmed empty stubs and zero-consumer umbrella facades (`72 → 44` Rust crates), unified `tantra-ledger` (`6 → 1`), and established the Boundary-Scoped Crate Convention (`docs/design/0001 §4.2`). However, an empirical audit of all 44 remaining `Cargo.toml` manifests and source trees combined with structural reverse-engineering of two industry-standard trading platforms — **Thinkorswim (`$HOME/tmp/thinkorswim`)** and **StockSharp (`github.com/StockSharp/{StockSharp,Connectors,Ecng}`)** — shows that Tantra still suffers from the classic *"over-fragmented domain / monolithic delivery"* anti-pattern:

1. **Fragmented micro-crates with zero `src/` consumers**: **12 of 44 Rust crates (27%)** have **zero `src/` imports** across the entire platform (`tantra-market-{zerodha,dhan}`, `tantra-exec-{router,audit,zerodha,upstox,angelone}`, `tantra-agent-{trader-loop,research,genetic}`, `tantra-runtime-{actors,testing}`), plus single-consumer micro-crates (`tantra-agent-tools` at 390 LOC, `tantra-agent-report` at 438 LOC).
2. **A 34,069-LOC HTTP monolith (`tantra-runtime-api-rest`)**: Absorbs ~15–20k LOC of pure domain/use-case orchestration (`experimental_analysis.rs` 3,172 LOC, `strategy_loop.rs` 2,590 LOC, `orders.rs` 1,593 LOC, `reports.rs` 1,065 LOC, `trade_journal.rs` 1,063 LOC, `options_chain.rs` 837 LOC), triggering 15 GiB LTO link-OOM hazards and forcing `tantra-ffi-py` (a Python wheel) to link `axum`, `tower`, and `http`.
3. **Upward & Lateral DAG Violations**:
   - **L2 → L3 Upward Edge**: `tantra-market-store` depends on `tantra-agent-analytics` solely for `PerformanceReport`.
   - **L1 Lateral Coupling**: `tantra-market-finance` depends on `tantra-ledger` for `journal::{segments, statutory}`.
   - **L3 API → Agent Chat Coupling**: `tantra-runtime-api` depends on `tantra-agent-chat-tools` in `[dependencies]`, pulling `tantra-ledger`, `tantra-agent-core`, `tantra-agent-chat`, and `tantra-agent-tools` into shared REST DTOs.
   - **Async/Transport Leakage into Core/Simulators**: `tantra-market-core` pulls `tokio`, `tokio-tungstenite`, `reqwest`, and `rand`; `tantra-exec-paper` depends on `tantra-exec-core` (forcing `wasm_js`/`getrandom`/`ahash` workarounds); `tantra-exec-zerodha` has `axum` in `[dependencies]`; `tantra-runtime-persistence` directly imports `tantra_agent_core::jobs` and `tantra_exec_core::OrderCorrelationStore`.
4. **L0 `tantra-core` Schema Bloat**: At `11,119 LOC`, `2,780 LOC` (25%) of `tantra-core` consists of high-level application/UI schemas (`trade_plan.rs` 969 LOC, `screener.rs` 927 LOC, `dossier.rs` 884 LOC) rather than canonical trading kernel primitives.

**Objective**: Consolidate **`44 → 21` cohesive, boundary-scoped Rust crates (`-52%`)** organized around **stacked reusability (`L0 → L6`)**, **Zero-I/O pure L1 compute cores**, **feature-gated infrastructure adapters** (eliminating per-broker crate explosion), **a thin HTTP/WS Composition Root**, and **CI-enforced Architectural Fitness Tests** (`cargo metadata`), while preserving full interoperability with Python (`tantra-ffi-py`, `tantra-strategies`, `tantra-adapters`, `tantra-data`) and Web/WASM (`tantra-ui-wasm`, `tantra-ui-web`).

---

## 1. Reference Architecture I: Thinkorswim (`$HOME/tmp/thinkorswim`)

### 1.1 Inspection Scope & Environment Note

Direct archive inspection (`zipfile` package/class enumeration across all JARs under `$HOME/tmp/thinkorswim/suit/1994.1.16/`) covers the installed Thinkorswim bootstrapper, Devexperts `dx*`/`qds` stack, and shared TOS client/platform libraries. Note that `$HOME/tmp/thinkorswim/suit.usergui.log` shows the updater halted at `checkRequireJreOrLaterInstalled` (host Java `27.0.1.1` vs required JRE `21.0.13.1`), so the outer desktop module (`module=usergui` — charts, ThinkScript, option chains UI) has not been downloaded to disk yet. Even without `usergui`, the `suit` + Devexperts + `tos-common-*` distribution cleanly exposes Thinkorswim's **multi-layer stacked reusability** and **module-boundary governance**.

### 1.2 Four-Layer Stacked Reusability & Three Release Cadences

Thinkorswim separates its codebase by **volatility and reuse horizon**, evidenced directly in three independent semantic version lines inside the same installation directory (`3.351`, `761.1.0`, `1994.1.16`):

| Layer | Version Line | Artifacts (JARs & Class Counts) | Bounded Responsibility |
|---|---|---|---|
| **Layer 0 — Cross-Cutting Primitives** | `3.351` / `761.1.0` | `dxlib-3.351.jar` (102), `toscommon-misc-util-761.1.0.jar` (72), `toscommon-timing-761.1.0.jar` (5), `toscommon-enumerable-761.1.0.jar` (6), `toscommon-localization-761.1.0.jar` (2) | SPI `ServiceProvider`, lock-free pools, `TosMath`, histograms/trees, explicit `Clock` / `TimeProvider` / `TradingTime` / `CalendarCST`, i18n. Zero trading business rules, zero network protocols. |
| **Layer 1 — Pure Domain Contracts & Models** | `3.351` / `1994.1.16` | `dxfeed-api-3.351.jar` (141), `tos-common-platform-api-1994.1.16.jar` (7, 13 KB), `tos-common-shared-TO-1994.1.16.jar` (4, 11 KB), `tos-transfer-object-architectural-testing-1994.1.16.jar` (1) | **API-only JARs**: market events (`Quote`, `Trade`, `Candle`, `Greeks`, `TheoPrice`, `Order`), pure `OrderBookModel`, `OptionChainsBuilder`, `Schedule`, `DXEndpoint`/`DXFeed`; platform SPI (`OrderManagementSystem`, `InstrumentDataProvider`, `Platform`); minimal shared transfer objects; automated TO architectural rule gate. |
| **Layer 2 — Wire Distribution Engine (SPI)** | `3.351` | `qds-3.351.jar` (568) | `com.devexperts.qd` matrix collectors, `qtp` binary codecs/SSL/shaping/delayed feeds, `rmi` RPC & load balancer, `com.dxfeed.*.impl` SPI providers. **Domain/UI callers depend only on `dxfeed-api`, never `qds`.** |
| **Layer 3 — Shared Client, Security & Design System** | `761.1.0` / `1994.1.16` | `tos-common-util-1994.1.16.jar` (45), `tos-common-platform-1994.1.16.jar` (11), `toscommon-client-761.1.0.jar` (85), `tos-seahorselaf-base-1994.1.16.jar` (208) | `audit/serialization` + `DeserializationAllowlist`, failover/availability impls, generic client widgets (tables, colorpicker, updown), and Seahorse LAF design tokens (`scheme/{color,font,scale}`) cleanly separated from widget skins. |
| **Layer 4 — Product Shell & OS Adapters** | `1994.1.16` | `tos-suit-1994.1.16.jar` (186), `tos-updater-base-1994.1.16.jar` (6) | OS integration (`unix/linux/mac/windows`), login, self-update lifecycle,Composition Root wiring `qds` + `tos-common-platform` at startup. |

### 1.3 Five Thinkorswim Lessons Mapped to Tantra

1. **Pure API Contract (`dxfeed-api`) vs Heavy Transport Engine (`qds`)**:
   Thinkorswim puts `Quote`/`Trade`/`OrderBookModel`/`OptionChainsBuilder`/`Schedule` in `dxfeed-api` (141 classes, zero sockets), while `qds` (568 classes of binary codecs, matrix collectors, SSL, shaping) is injected via Java `ServiceLoader` SPI at runtime.
   - *Tantra gap*: `tantra-market-core` mixes feed traits and pure tick coalescing with `tokio`, `tokio-tungstenite`, `reqwest`, and `rand`. Extracting pure data models into **`tantra-market-compute`** (L1, WASM-clean) and async sockets into **`tantra-market-feeds`** (L2) reproduces the `dxfeed-api` / `qds` split cleanly.
2. **Microscopic Shared Transfer Objects (`tos-common-shared-TO` + `tos-common-platform-api`)**:
   The cross-process Transfer Object kernel (`tos-common-shared-TO`) is just **4 classes (11 KB)** and the platform capability API (`tos-common-platform-api`) is just **7 classes (13 KB)** (`OrderManagementSystem`, `InstrumentDataProvider`, `Platform`). Application workflows own their own DTOs instead of stuffing every screen's schema into the shared TO jar.
   - *Tantra gap*: `tantra-core` has grown to `11,119 LOC` because workflow/UI schemas (`trade_plan.rs`, `screener.rs`, `dossier.rs` = `2,780 LOC`) live inside L0. Extracting them into the `tantra-research` crate (inside the `tantra-core` workspace, depends on `tantra-core` only) restores a lean kernel.
3. **Architectural Fitness Testing (`tos-transfer-object-architectural-testing`)**:
   Thinkorswim ships an explicit architectural testing artifact (`TransferObjectRuleExemption`) that verifies boundary/serialization rules automatically in CI instead of relying on code review alone.
   - *Tantra action*: Promote `tantra-agent/crates/tantra-agent-chat/tests/dependency_rules.rs` into a workspace-wide **Architectural Fitness Suite** enforcing the L0–L6 DAG, Zero-Tokio/Zero-Clock rules, connector isolation, and FFI hygiene via `cargo metadata`.
4. **Design Tokens Separated from Product Shell (`tos-seahorselaf-base` vs `toscommon-client` vs `tos-suit`)**:
   Color/font/scale tokens live independently of reusable chart/table components, which live independently of the desktop application shell.
   - *Tantra confirmation*: Matches `tantra-ui-core` (tokens, chart scenes, headless view-models) → `tantra-ui-wasm` → `tantra-ui-web` (`--color-*` / `--dv-*` Dockview bridge in Plan `0020`).
5. **Clock & Security Allowlist Primitives (`toscommon-timing`, `DeserializationAllowlist`)**:
   Matches Tantra's existing Zero-Clock invariant and closed-schema `Decision` (`#[serde(deny_unknown_fields)]`) governance.

---

## 2. Reference Architecture II: StockSharp (`StockSharp/StockSharp`, `Connectors`, `Ecng`)

### 2.1 Verified Assembly Dependency Graph

Inspection of `StockSharp.slnx`, `AGENTS.md`, `StockSharp/Connectors/common_connectors.props`, `StockSharp/Ecng`, and individual `.csproj` files reveals one of the cleanest Event-Driven + Message-First + Hexagonal trading architectures in open-source algorithmic trading:

```mermaid
flowchart BT
    Ecng["Ecng.* + Localization + Media.Names\n(L0 Utilities, Logging, Net, Serialization, GeneticSharp)"]
    Messages["Messages\n(L1 Pure Message Contracts & IMessageAdapter Ports)"]
    Matching["MatchingEngine\n(Depends ONLY on Messages!)"]
    Connectors["StockSharp/Connectors/* (200+ Brokers)\n(Depend ONLY on Messages + Media.Names + Ecng.Net!)"]
    Fix["Fix.Core\n(Depends ONLY on Messages + Media.Names + Ecng.Net)"]
    BE["BusinessEntities\n(Rich Entities + Segregated ISP Providers)"]
    UiIfaces["Charting.Interfaces / Alerts.Interfaces"]
    Algo["Algo\n(Connector + Russian-Doll IMessageAdapter Pipeline + 15 Domain Folders)"]
    Indicators["Algo.Indicators"]
    Testing["Algo.Testing\n(HistoryEmulationConnector)"]
    Strategies["Algo.Strategies\n(Strategy, Risk/PnL/Orders + Genetic)"]
    Apps["JS-* Packages / DesktopDriver.Mcp / StockSharpApps"]

    Messages --> Ecng
    Matching --> Messages
    Connectors --> Messages
    Connectors --> Ecng
    Fix --> Messages
    Fix --> Ecng
    BE --> Messages
    BE --> Ecng
    Algo --> BE
    Algo --> UiIfaces
    Indicators --> Algo
    Testing --> Algo
    Testing --> Matching
    Strategies --> Testing
    Strategies --> UiIfaces
    Apps --> Strategies
```

### 2.2 Core StockSharp DDD Patterns Worth Incorporating

| StockSharp Pattern | Verified Mechanism in Source | How Tantra Should Incorporate It |
|---|---|---|
| **1. Message-First Kernel (`Messages`)** | `Messages.csproj` depends **only** on `Localization`, `Ecng.Logging`, `Ecng.Linq`. Defines every wire/bus event (`MarketDataMessage`, `Level1ChangeMessage`, `QuoteChangeMessage`, `CandleMessage`, `OrderRegisterMessage`, `ExecutionMessage`, `PortfolioMessage`, `PositionChangeMessage`) and the core port (`IMessageAdapter`, `IMessageAdapterWrapper`, `IMessageChannel`, `IMessageTransport`). Zero BusinessEntities, zero Algo. | Keep canonical events/orders/IDs/decisions/ports in **`tantra-core`** (`L0`). Strip UI dossiers and interactive report schemas (`trade_plan`, `screener`, `dossier`) out to **`tantra-research`** (L0-adjacent, `tantra-core` workspace). |
| **2. Isolated Paper Matching Engine (`MatchingEngine`)** | `MatchingEngine.csproj` depends **only on `Messages.csproj`** (zero `BusinessEntities`, zero `Algo`, zero `Risk`, zero I/O). | Make **`tantra-exec-paper`** (`L1`) depend **only on `tantra-core`** (optionally checking risk via an injected L0 trait rather than pulling `tantra-exec-core`'s tokio/rng/HTTP stack), matching StockSharp `MatchingEngine` and giving `tantra-ui-wasm` zero-friction `wasm32` compilation. |
| **3. Strict Connector Isolation (`StockSharp/Connectors`)** | Verified in `common_connectors.props` and `Zerodha/Zerodha.csproj`: **all 200+ connectors depend strictly on `Messages` + `Media.Names` + `Ecng.Net`**. Connectors have zero knowledge of `BusinessEntities`, `Algo`, `Strategies`, `Portfolio`, `Risk`, `Reporting`, or UI! | Enforce the exact same rule on **`tantra-market-feeds`** and **`tantra-exec-brokers`** (`L2`): depend **only** on `tantra-core` (+ `tantra-market-compute` / `tantra-exec` core traits). Never import `tantra-ledger`, `tantra-runtime-*`, `tantra-agent-*`, or `axum` inside broker adapters. |
| **4. Interface Segregation Principle (ISP) on `BusinessEntities`** | Instead of one giant God-context trait, `BusinessEntities` defines fine-grained provider roles: `IMarketDataProvider`, `ITransactionProvider`, `ISubscriptionProvider`, `ISecurityProvider`, `IPortfolioProvider`, `IPositionProvider`, `ITimeProvider`, unified only at the `IConnector` / runtime boundary. | Split Tantra's coarse ports into segregated L0 traits in `tantra-core::ports` (`ExecutionPort`, `MarketDataPort`, `SubscriptionPort`, `FeeSchedulePort`, `SessionStorePort`, `OrderCorrelationPort`, `Clock`). Eliminates `tantra-runtime-persistence → tantra-agent-core/exec-core` and `tantra-market-finance → tantra-ledger` cross-coupling! |
| **5. Folder Modularity inside Cohesive Assemblies (`Algo`)** | `Algo` does **not** create 15 micro-projects for `Basket`, `Candles`, `Commissions`, `Derivatives`, `Expressions`, `Latency`, `PnL`, `PositionManagement`, `Positions`, `Risk`, `Slippage`, `Statistics`, `Storages`, `Testing`. They live as cohesive namespaces/modules inside one `Algo` assembly, alongside the **Russian-Doll `IMessageAdapter` Wrapper Pipeline** (`Basket` → `Heartbeat` → `Latency` → `Level1DepthBuilder` → `FilteredMarketDepth` → `FillGaps` → `Offline`). | Consolidate `tantra-exec-{core,auth,router,audit}` into one cohesive **`tantra-exec`** with a composable StockSharp-style execution wrapper pipeline (`RateLimited` → `RiskGated` → `Audited` → `ResilientRouter`); consolidate `tantra-runtime-{actors,strategy,backtest,jobs,testing}` into **`tantra-runtime-engine`**; consolidate `tantra-agent`'s 13 crates into **3**. |
| **6. Parity via Shared Pipeline (`Algo.Testing`)** | `HistoryEmulationConnector` reuses the exact same `Connector` + `IMessageAdapter` pipeline as live trading, swapping only the bottom transport adapter for `MarketDataStorage` + `MatchingEngine`. | Unify live/paper/backtest strategy loops inside **`tantra-runtime-engine`** over a single `ExecutionPort` + `MarketDataPort` + injected `Clock`, removing duplicated simulation logic between `backtest` and `paper`/`api-rest`. |
| **7. Thin UI Interface Contracts (`Charting.Interfaces`, `Alerts.Interfaces`) + Decoupled JS Widgets (`JS-*`)** | Tiny interface assemblies prevent `Algo`/`Strategies` from importing WPF/Avalonia/JS frameworks, while `JS-Charts`, `JS-TradingControls`, `JS-Diagram`, `JS-Grids`, `JS-Indicators` remain standalone UI packages. | Preserve **`tantra-ui-core`** (pure view-models/chart scenes/tokens) and **`tantra-ui-wasm`** as decoupled from native CLI/TUI/Axum (`tantra-app`), serving `tantra-ui-web` Dockview panes cleanly. |

### 2.3 Two StockSharp Anti-Patterns Tantra Must NOT Copy

1. **Do NOT move `Risk` / `PnL` / `Portfolio` up into `L3 Algo`**: StockSharp embeds `Risk/`, `PnL/`, `Positions/`, and `Commissions/` inside `Algo.csproj` (alongside `Storages/` disk I/O and `Ecng.Net` networking). Tantra's **L1 Zero-I/O, Zero-Clock, Zero-Float `tantra-risk` and `tantra-ledger`** separation is architecturally superior because it guarantees SEBI sub-15 µs deterministic pre-trade gating, double-entry FIFO auditability, property-based testing (`proptest`), and native WASM execution without network dependencies. Keep `tantra-risk`, `tantra-ledger`, and `tantra-market-compute` strictly in **L1**.
2. **Do NOT create 1 Crate per Broker in Rust**: StockSharp separates 200+ connectors into a sibling `StockSharp/Connectors` repo excluded from `StockSharp_Tests.slnx` to keep IDE/CI builds fast. In Rust, keeping separate workspace crates per broker (`tantra-market-{zerodha,dhan}`, `tantra-exec-{zerodha,upstox,angelone}`) bloats `Cargo.lock`, workspace member graphs, and LTO times while currently having zero workspace consumers. Instead, place live feeds in **`tantra-market-feeds`** and live brokers in **`tantra-exec-brokers`** using **Cargo `feature` flags** (`features = ["zerodha", "upstox", "angelone"]`, `features = ["zerodha", "dhan"]`) so callers can compile zero, one, or all brokers cleanly.

---

## 3. Empirical Audit of Tantra's Current Topology (`44` Crates)

Verified directly across all 9 Rust workspaces (`Cargo.toml` manifests, `src/` LOC counts, and cross-workspace `use` references):

### 3.1 Current Inventory & Consumer Audit

| Workspace | Tier | Current Crates | Total `src/` LOC | `0`-Consumer Crates (across workspace `src/`) | Observed Structural Smells |
|---|---|---|---|---|---|
| `tantra-core` | L0 | **1** (`tantra-core`) | 11,119 | 0 | `2,780 LOC` (25%) is app/UI workflows (`trade_plan.rs` 969, `screener.rs` 927, `dossier.rs` 884). |
| `tantra-risk` | L1 | **1** (`tantra-risk`) | 4,920 | 0 | Cleanest domain crate; keep isolated in L1. |
| `tantra-ledger` | L1 | **1** (`tantra-ledger`) | 11,471 | 0 | Clean unified L1 Heart (`6 → 1` in Plan `0025`). |
| `tantra-market` | L1/L2 | **6** (`core`, `indicators`, `finance`, `store`, `zerodha`, `dhan`) | 37,220 | **2** (`zerodha` 1,079, `dhan` 1,239) | `market-core` leaks `tokio`/`reqwest`/`tungstenite`; `market-store` has **L2→L3 upward edge** to `tantra-agent-analytics`; `market-finance` pulls `tantra-ledger` for `statutory`/`segments`. |
| `tantra-exec` | L1/L2 | **8** (`core`, `auth`, `router`, `audit`, `paper`, `zerodha`, `upstox`, `angelone`) | 17,557 | **5** (`router`, `audit`, `zerodha`, `upstox`, `angelone`) | `exec-paper` pulls `exec-core` (WASM `getrandom` tax); `exec-zerodha` pulls `axum` in `[dependencies]`; 5 crates unwired in `api-rest`. |
| `tantra-agent` | L3A | **13** (`core`, `llm`, `replay`, `trader-loop`, `research`, `analytics`, `genetic`, `mcp`, `tools`, `report`, `chat`, `chat-tools`, `acp`) | 40,261 | **3** (`trader-loop` 190, `research` 2,152, `genetic` 1,660) + 1-consumer micro-crates (`tools` 390, `report` 438) | Excessive crate boundary overhead (13 crates for 40k LOC); `agent-core` carries optional `sqlx` persistence feature. |
| `tantra-runtime` | L3B | **8** (`actors`, `api`, `api-rest`, `backtest`, `jobs`, `persistence`, `strategy`, `testing`) | 70,192 | **2** (`actors` 4,062, `testing` 195) | **`api-rest` is a 34,069-LOC monolith** (20 tantra + 28 ext deps, LTO OOM); `api` depends on `agent-chat-tools`; `persistence` imports `agent-core::jobs` & `exec-core::OrderCorrelationStore`. |
| `tantra-ffi` | L4 | **2** (`codegen`, `py`) | 3,721 | 0 (bins/cdylib) | **`tantra-ffi-py` depends on `tantra-runtime-api-rest` + `axum` + `tower` + `http`!** |
| `tantra-ui` | L5 | **4** (`core`, `api-wasm`, `cli`, `tui`) | 27,611 | 0 (bins/wasm) | `cli` imports `api-rest` + `tui` + 6 `agent-*` crates; `api-wasm` name obscures role (`tantra-ui-wasm`). |
| **Total** | **L0–L5** | **44 Rust Crates** | **224,072** | **12 zero-consumer crates** | Target cleanly compresses to **21 Rust crates**. |

### 3.2 Eight Verified Coupling Defects to Remediate

1. **`tantra-market-store → tantra-agent-analytics` (L2 → L3 Upward Violation)**:
   `tantra-market/crates/tantra-market-store/src/export/{json,csv,markdown,writer}.rs` imports `tantra_agent_analytics::PerformanceReport`. Fix: lift the pure `PerformanceSummary` / report export DTO into L0 `tantra-core` (or `tantra-ledger::performance`), breaking the upward edge.
2. **`tantra-market-finance → tantra-ledger` (L1 Sibling Lateral Edge)**:
   `tantra-market/crates/tantra-market-finance/src/india/costs/mod.rs:9` re-exports `pub use tantra_ledger::journal::{segments, statutory};`, used by `studies/{spreads,options_events}.rs`. Fix: place pure static statutory rate schedules or a segregated `FeeSchedulePort` / `SegmentRateTable` in L0 `tantra-core` so L1 `tantra-market-compute` and `tantra-ledger` remain strictly orthogonal siblings.
3. **`tantra-market-core` Async Transport Leakage**:
   Bundling `tokio`, `tokio-tungstenite`, `reqwest`, and `rand` inside `tantra-market-core` forces async/network transitive dependencies onto non-network consumers. Fix: separate pure in-memory data models (`OrderBookModel`, `CoalescingTickBuffer`, `BarBuilder`, `MarketDataPort`) into **`tantra-market-compute`** (L1, WASM-clean) and async WebSocket/HTTP connectors into **`tantra-market-feeds`** (L2).
4. **`tantra-exec-paper → tantra-exec-core` WASM Friction**:
   `tantra-exec-paper` currently depends on async `tantra-exec-core`, requiring explicit WASM `getrandom` v0.2/v0.4 feature shims in `tantra-exec-paper/Cargo.toml`. Fix: make `tantra-exec-paper` depend solely on `tantra-core` (plus a trait-injected `PreTradeRiskCheck` / optional `tantra-risk` pure check), exactly mirroring StockSharp's `MatchingEngine → Messages`.
5. **`tantra-ffi-py → tantra-runtime-api-rest + axum + tower + http`**:
   Because non-HTTP service logic (`strategy_loop`, `experimental_analysis`, runners) was built directly inside `tantra-runtime-api-rest`, the Python extension wheel links an HTTP web framework (`axum`/`tower`/`http`). Fix: move use-case orchestration into **`tantra-runtime-engine`** (`L3`), so `tantra-ffi-py` links only domain/engine crates + PyO3/Arrow.
6. **`tantra-runtime-api → tantra-agent-chat-tools` Edge Bleed**:
   Putting `tantra-agent-chat-tools` in `tantra-runtime-api/Cargo.toml` `[dependencies]` pulls agent execution, chat sessions, and ledger types into a crate intended to be a pure OpenAPI 3.1 contract crate. Fix: keep only serializable schema DTOs in `tantra-runtime-api`; wire `agent-desk` exclusively inside `tantra-runtime-server` (Composition Root).
7. **`tantra-exec-zerodha → axum` in `[dependencies]`**:
   Broker adapters should use pure `HttpTransport`/`WebSocketTransport` ports (as in Thinkorswim's `dxfeed-api`/`qds` and StockSharp's `Connectors`), never pulling an HTTP server framework like `axum` in non-dev `[dependencies]`.
8. **`tantra-runtime-persistence → tantra-agent-core` & `tantra-exec-core`**:
   `persistence/src/{monitor,sessions,correlation}.rs` imports concrete crates from `agent-core` and `exec-core`. Fix: place `SessionStorePort` and `OrderCorrelationPort` traits in L0 `tantra-core::ports` (or dedicated runtime port traits), turning `tantra-runtime-persistence` into a strict hexagonal infrastructure adapter.

---

## 4. Design Synthesis Matrix & Target DAG (`44 → 21` Crates)

### 4.1 Comparative Architectural Synthesis

| Dimension | Thinkorswim (`suit` + `dx` + `qds`) | StockSharp (`StockSharp` + `Connectors`) | Tantra Current (`44` Crates) | Tantra Target (`21` Crates) |
|---|---|---|---|---|
| **Kernel Discipline** | `tos-common-shared-TO` (4 classes, 11 KB) + `tos-common-platform-api` (7 classes, 13 KB) | `Messages` (pure DTOs + `IMessageAdapter` ports; zero BusinessEntities/Algo) | `tantra-core` (`11,119 LOC`; bloated with `trade_plan`/`screener`/`dossier`) | **`tantra-core` (`L0`, 1 crate)**: lean value objects, `Decision`, events, ISP ports (~6.5k LOC) |
| **Pure Compute vs Wire Transport** | `dxfeed-api` (models/chains/book) vs `qds` (binary collectors/codecs via SPI) | `MatchingEngine → Messages`; `Algo.Indicators → Algo` | `tantra-market-core` leaks `tokio`/`reqwest`; `exec-paper` pulls `exec-core` | **L1 (`4`)**: `risk`, `ledger`, `market-compute`, `exec-paper` — all **Zero-I/O, Zero-Float, `wasm32`-clean** |
| **Broker / Feed Isolation** | `InstrumentDataProvider` / `OrderManagementSystem` SPI | 200+ Connectors depend **only** on `Messages + Net` | 5 empty/unwired broker crates + `zerodha → axum` | **L2 (`4`)**: `market-store`, `market-feeds` (feature-gated), `exec` (decorator stack), `exec-brokers` (feature-gated) |
| **Execution Pipeline** | `Platform` failover + `audit/serialization` | Russian-Doll `IMessageAdapter` wrappers (`HeartBeat` → `Latency` → `FillGaps` → `Router`) | Split across `exec-{core,auth,router,audit}` (2 have 0 consumers) | **`tantra-exec`**: unified composable decorator pipeline (`RateLimited` → `RiskGated` → `Audited` → `ResilientRouter`) |
| **Use-Case vs Delivery Split** | `tos-common-platform` vs `tos-suit` desktop shell | `Algo` + `Algo.Testing` vs `DesktopDriver.Mcp` / `JS-*` | `api-rest` (`34k LOC` god crate mixing domain studies, loops, HTTP & WS) | **`tantra-runtime-engine`** (use cases/actors/backtest/jobs) + **`tantra-runtime-server`** (thin ~8k LOC HTTP/WS Composition Root) |
| **Architectural Testing** | `tos-transfer-object-architectural-testing` JAR | `StockSharp_CI.slnx` / `StockSharp_Tests.slnx` split | `dependency_rules.rs` covers `tantra-agent-*` only | **Workspace Architectural Fitness Suite** (enforces L0–L6 DAG, WASM purity, Zero-Float, ISP boundaries in CI) |

### 4.2 Target Dependency DAG (`21` Rust Crates + L6 Python / Web)

```mermaid
flowchart BT
    L0["L0: tantra-core\n(Value Objects, Events, Decision, ISP Ports, Calendar)"]

    subgraph L1["L1 — Pure Zero-I/O, Zero-Clock, Zero-Float, WASM-Safe Engines (4)"]
        Risk["tantra-risk"]
        Ledger["tantra-ledger"]
        MktCompute["tantra-market-compute\n(indicators + finance + book/coalesce models)"]
        Paper["tantra-exec-paper\n(MatchingEngine; deps: core [+ risk trait])"]
    end

    subgraph L2["L2 — Domain Infrastructure & Feature-Gated Adapters (4)"]
        MktStore["tantra-market-store\n(Parquet/CAS Lakehouse v3)"]
        MktFeeds["tantra-market-feeds\n(WS/SSE + features: zerodha, dhan)"]
        Exec["tantra-exec\n(Auth + Decorator Pipeline + WAL Audit)"]
        ExecBrokers["tantra-exec-brokers\n(features: zerodha, upstox, angelone)"]
    end

    subgraph L3["L3 — AI Intelligence & Application Runtime (7)"]
        AgentCore["tantra-agent-core\n(pure tools, prompt, analytics, genetic)"]
        AgentLlm["tantra-agent-llm\n(LLM providers + SHA-256 replay WAL)"]
        AgentDesk["tantra-agent-desk\n(chat, chat-tools, research, trader-loop, mcp, acp)"]
        RtEngine["tantra-runtime-engine\n(actors, strategy, backtest, jobs, studies, testing)"]
        RtPersist["tantra-runtime-persistence\n(SQLx repos implementing L0/L3 ports)"]
        RtApi["tantra-runtime-api\n(OpenAPI 3.1 DTOs, client)"]
        RtServer["tantra-runtime-server\n(Thin Axum/WS Composition Root + Auth/CORS)"]
    end

    subgraph L4["L4 — Interop Bridges (2)"]
        FfiGen["tantra-ffi-codegen"]
        FfiPy["tantra-ffi-py\n(PyO3 + Arrow PyCapsule; NO axum/tower)"]
    end

    subgraph L5["L5 — Presentation & Workstations (3 + Web)"]
        UiCore["tantra-ui-core\n(tokens, chart scenes, headless VMs)"]
        UiWasm["tantra-ui-wasm\n(wasm-bindgen for tantra-ui-web)"]
        UiApp["tantra-app\n(CLI + optional TUI + serve)"]
        Web["tantra-ui-web (Next.js / Dockview)"]
    end

    subgraph L6["L6 — Python Research & Adapters"]
        Py["tantra-strategies / tantra-adapters / tantra-data / tantra-examples"]
    end

    L1 --> L0
    MktStore --> L0
    MktFeeds --> MktCompute
    Exec --> Risk
    Exec --> L0
    ExecBrokers --> Exec

    AgentCore --> Risk
    AgentLlm --> AgentCore
    AgentDesk --> AgentLlm
    AgentDesk --> Ledger

    RtPersist --> Ledger
    RtPersist --> Risk
    RtEngine --> Paper
    RtEngine --> MktStore
    RtEngine --> MktCompute
    RtEngine --> Exec
    RtEngine --> Ledger
    RtEngine --> RtPersist
    RtApi --> Risk
    RtApi --> Ledger

    RtServer --> RtEngine
    RtServer --> RtApi
    RtServer --> AgentDesk
    RtServer --> MktFeeds
    RtServer --> ExecBrokers

    FfiGen --> RtApi
    FfiPy --> RtEngine
    FfiPy --> RtApi
    FfiPy --> MktCompute
    FfiPy --> Paper

    UiCore --> MktCompute
    UiWasm --> UiCore
    UiWasm --> Paper
    UiApp --> RtApi
    UiApp --> RtEngine
    UiApp --> AgentDesk
    Web --> UiWasm
    Web --> RtApi
    Py --> FfiPy
```

*(Note: L0 edge inheritance via lower tiers is shown structurally; transitive edges to `tantra-core` omitted for readability where implied.)*

---

## 5. Target Crate Specifications (`44 → 21` Mapping & Interoperability)

### 5.1 Complete Consolidation Mapping Table

| # | Target Crate | Tier | Targetability | Merges / Replaces Current Crate(s) | Cargo Features | Owned Bounded Context & Allowed Deps |
|---|---|---|---|---|---|---|
| **1** | `tantra-core` | L0 | Native + `wasm32` | `tantra-core` (slimmed) | `schemars` | Value Objects (`Price`, `Quantity`, `Money`, IDs), `Order`/`Fill`/`MarketEvent`/`Decision`, `Calendar`, `PerformanceSummary`, `SecretString`, ISP `ports` (`ExecutionPort`, `MarketDataPort`, `SubscriptionPort`, `FeeSchedulePort`, `SessionStorePort`, `OrderCorrelationPort`, `Clock`), India statutory schedule constants. **Deps**: std/serde/rust_decimal/chrono/uuid/zeroize/schemars only. |
| **2** | `tantra-risk` | L1 | Native + `wasm32` | `tantra-risk` | — | Sub-15 µs pre-trade risk gate (SEBI algo ID, OTR, price bands, reduce-only, freeze limits). **Deps**: `tantra-core`. |
| **3** | `tantra-ledger` | L1 | Native + `wasm32` | `tantra-ledger` | — | OMS state machine, FIFO tax-lot portfolio, double-entry journal, allocation, performance attribution, statutory tax breakdown. **Deps**: `tantra-core`, `tantra-risk`. |
| **4** | `tantra-market-compute` | L1 | Native + `wasm32` | `tantra-market-indicators` + `tantra-market-finance` + pure models from `tantra-market-core` | — | **Zero-I/O, Zero-Tokio**: 100+ StockSharp indicators, Black-Scholes/Greeks/IV, statistical studies, `OrderBookModel`, `CoalescingTickBuffer`, `OptionChainsBuilder`, `Schedule`, `CostSchedule` impls. **Deps**: `tantra-core` (no `tantra-ledger` dep!). |
| **5** | `tantra-exec-paper` | L1 | Native + `wasm32` | `tantra-exec-paper` (decoupled) | — | Deterministic L2 paper matching engine & simulated accounts. **Deps**: `tantra-core` (optional risk check via L0 trait; **drops `tantra-exec-core`**). |
| **6** | `tantra-market-store` | L2 | Native | `tantra-market-store` (repaired) | — | Parquet / DuckDB-compatible CAS Lakehouse v3 store & exporters. **Deps**: `tantra-core`, `tantra-market-compute`, `tokio`, `parquet`/`arrow` (**drops `tantra-agent-analytics`**). |
| **7** | `tantra-market-feeds` | L2 | Native | `tantra-market-core` (async WS/SSE/reconnect) + `tantra-market-zerodha` + `tantra-market-dhan` | `zerodha`, `dhan` | Async WebSocket/HTTP feed transports, reconnect manager, ticker coalescing actors, broker binary decoders. **Deps**: `tantra-core`, `tantra-market-compute`, `tokio`, `tokio-tungstenite`, `reqwest`. |
| **8** | `tantra-exec` | L2 | Native | `tantra-exec-core` + `tantra-exec-auth` + `tantra-exec-router` + `tantra-exec-audit` | — | Headless TOTP/session auth, **StockSharp-inspired Execution Decorator Pipeline** (`RateLimited` → `FreezeSlicer` → `RiskGated` → `HashChainedAuditWAL` → `ResilientRouter`), execution ports. **Deps**: `tantra-core`, `tantra-risk`, `tokio`, `reqwest`, `sha2`. |
| **9** | `tantra-exec-brokers` | L2 | Native | `tantra-exec-zerodha` + `tantra-exec-upstox` + `tantra-exec-angelone` | `zerodha`, `upstox`, `angelone` | Concrete REST/WS broker order adapters implementing `tantra-exec` ports. **Deps**: `tantra-core`, `tantra-exec`, `reqwest`, `tokio-tungstenite` (**zero `axum`**, zero `ledger`/`runtime`/`agent`). |
| **10** | `tantra-agent-core` | L3A | Native + `wasm32` | `tantra-agent-core` (minus optional sqlx) + `tantra-agent-tools` + `tantra-agent-analytics` + `tantra-agent-genetic` + pure `tantra-agent-report` builders | `testing` | **Pure Zero-I/O AI Domain** (Rule R3 preserved): closed `Decision` parser, grounding checks, pure tool traits, DSR/PBO/Monte Carlo analytics, Odysseus genetic rule builder, prompt schema & narrative report builders. **Deps**: `tantra-core`, `tantra-risk` (**no `tokio`, `reqwest`, `sqlx`, `ledger`**). |
| **11** | `tantra-agent-llm` | L3A | Native | `tantra-agent-llm` + `tantra-agent-replay` | — | Async LLM provider clients (OpenAI/Anthropic/Gemini/Ollama streaming) + cryptographic SHA-256 JSONL/SQLite prompt & decision replay WAL. **Deps**: `tantra-core`, `tantra-risk`, `tantra-agent-core`, `reqwest`, `sqlx`, `tokio` (**no `axum` in runtime deps**). |
| **12** | `tantra-agent-desk` | L3A | Native | `tantra-agent-chat` + `tantra-agent-chat-tools` + `tantra-agent-research` + `tantra-agent-trader-loop` + `tantra-agent-mcp` + `tantra-agent-acp` | `chat`, `research`, `trader-loop`, `mcp`, `acp` | Agent runtime protocol & workspace sessions (`tantra-mcp`, `tantra-acp` bins + conversational analyst + autonomous loop). Internal module barriers enforce Rule R2 (`chat` ↔ `trader_loop` isolated) & Rule R4 (`chat_tools` is the sole module reading `tantra-ledger` types). |
| **13** | `tantra-runtime-engine` | L3B | Native | `tantra-runtime-actors` + `tantra-runtime-strategy` + `tantra-runtime-backtest` + `tantra-runtime-jobs` + `tantra-runtime-testing` + non-HTTP logic from `api-rest` | — | **Application Service / Use-Case Layer**: supervised Tokio pipeline, strategy dispatch, unified live/paper/backtest loop (`HistoryEmulation` parity), job scheduler, `experimental_analysis`, `strategy_loop`, `options_chain`, `portfolio_valuation`, `reports`, `dossiers`. **Deps**: L0–L2 + `tantra-runtime-persistence` (injected `BrokerExecutor`/`MarketDataFeed` traits; **zero `axum`**, zero concrete broker drivers). |
| **14** | `tantra-runtime-persistence` | L3B | Native | `tantra-runtime-persistence` (decoupled) | — | SQLx Postgres/SQLite SSOT implementing L0 `SessionStorePort`, `OrderCorrelationPort`, `OrderLedger`, `ApprovalQueue`, `LoopSessionStore`, `TradingState`. **Deps**: `tantra-core`, `tantra-ledger`, `tantra-risk`, `sqlx`, `tokio` (**drops direct `agent-core`/`exec-core` deps**). |
| **15** | `tantra-runtime-api` | L3B | Native (+ `wasm32` DTOs) | `tantra-runtime-api` (cleaned) (`trade_plan`/`screener`/`dossier` live in `tantra-research`) | `client` | **Single Source of Truth HTTP/WS Contract**: OpenAPI 3.1 `schemars` DTOs, request/response envelopes, feature-gated `reqwest` typed HTTP/WS client. **Drops `tantra-agent-chat-tools`** (`zero` agent deps!). |
| **16** | `tantra-runtime-server` | L3B | Native | `tantra-runtime-api-rest` (slimmed to thin delivery + Composition Root) | `zerodha`, `upstox`, `angelone`, `dhan` | Thin ~8k-LOC Axum REST/WS router, fail-closed `auth_middleware`, CORS/rate-limit/body-caps, `tantra-serve` binary Composition Root wiring `engine` + `agent-desk` + `exec-brokers` + `market-feeds`. |
| **17** | `tantra-ffi-codegen` | L4 | Native (CLI) | `tantra-ffi-codegen` | — | Generates JSON Schema, TypeScript (`tantra-ui-web`), and Python Pydantic contracts from `tantra-core` + `tantra-runtime-api`. |
| **18** | `tantra-ffi-py` | L4 | Native (cdylib) | `tantra-ffi-py` (decoupled) | — | PyO3 ABI3 extension (`tantra._tantra`) + zero-copy Arrow C-Stream `PyCapsule` + GIL-safe `StrategyRunner` (`py.detach`). **Deps**: `core`, `risk`, `ledger`, `market-compute`, `exec-paper`, `runtime-engine`, `runtime-api` (**drops `api-rest`, `axum`, `tower`, `http`**). |
| **19** | `tantra-ui-core` | L5 | Native + `wasm32` | `tantra-ui-core` | — | Seahorse-inspired design tokens, platform-agnostic chart/overlay scene graph, indicator view-models, headless studio state. **Deps**: `tantra-core`, `tantra-market-compute`, `tantra-risk`. |
| **20** | `tantra-ui-wasm` | L5 | `wasm32` (cdylib) | `tantra-ui-api-wasm` (renamed) | — | `wasm-bindgen` bridge for in-browser charts, payoff curves, and client-side paper trading sandbox (`tantra-ui-web`). **Deps**: `tantra-core`, `tantra-ui-core`, `tantra-exec-paper`, `tantra-market-compute`. |
| **21** | `tantra-app` | L5 | Native (bin) | `tantra-cli` + `tantra-tui` | `tui` (default), `serve` | Unified `tantra` workstation binary (`cli` commands, agentic `ratatui` TUI, optional embedded `runtime-server` via `--features serve`). Remote mode uses `tantra-runtime-api::client`; local mode calls `tantra-runtime-engine` + `tantra-agent-desk`. |

**Workspace Count Summary**:
- `tantra-core`: `1 → 1` (slimmed kernel)
- `tantra-risk`: `1 → 1`
- `tantra-ledger`: `1 → 1`
- `tantra-market`: `6 → 3` (`compute`, `store`, `feeds`)
- `tantra-exec`: `8 → 3` (`paper`, `exec`, `brokers`)
- `tantra-agent`: `13 → 3` (`core`, `llm`, `desk`)
- `tantra-runtime`: `8 → 4` (`engine`, `persistence`, `api`, `server`)
- `tantra-ffi`: `2 → 2` (`codegen`, `py`)
- `tantra-ui`: `4 → 3` (`core`, `wasm`, `app`)
- **Total**: **`44 → 21` crates (`−23` crates / `−52.3%`)**.

### 5.2 Deep-Dive: Solving the Key Domain Boundaries

#### A. Segregated Ports in `tantra-core::ports` (StockSharp ISP + Thinkorswim API)
Splitting monolithic provider traits into small role-specific traits in L0 breaks circular and lateral dependencies across L1–L3:
- `MarketDataPort` & `SubscriptionPort` (implemented by `tantra-market-feeds` and `tantra-market-store`, consumed by `tantra-runtime-engine`)
- `ExecutionPort` & `OrderCorrelationPort` (implemented by `tantra-exec`, `tantra-exec-paper`, and `tantra-runtime-persistence`, consumed by `tantra-runtime-engine`)
- `FeeSchedulePort` (interface in `tantra-core`, implemented by `tantra-market-compute` and `tantra-ledger`)
- `SessionStorePort` (interface in `tantra-core`, implemented by `tantra-runtime-persistence`, consumed by `tantra-agent-desk`)
- `Clock` (explicit deterministic time trait injected everywhere; zero `Utc::now()` in L0/L1/L3-core)

#### B. Preserving `tantra-agent` Rules R1–R4 in the `13 → 3` Consolidation
`tantra-agent/crates/tantra-agent-chat/tests/dependency_rules.rs` encodes four safety invariants:
1. **R1 (No Agent → Runtime/Exec/Market)**: Completely preserved at the **crate level** across `tantra-agent-{core,llm,desk}`. Compute engines continue to enter through trait ports (`quant_ports`) wired at `tantra-runtime-server`.
2. **R2 (Chat ↔ Trader-Loop Isolation)**: Preserved inside `tantra-agent-desk` via **feature-gated top-level modules** (`mod chat`, `mod trader_loop`, `mod research`) backed by a workspace architectural test asserting zero `crate::chat` imports inside `src/trader_loop/` and zero `crate::trader_loop` imports inside `src/chat/`.
3. **R3 (Pure Tools)**: Preserved at the **crate level** because `tools` merges into **`tantra-agent-core`**, which strictly bans `tokio`, `reqwest`, `sqlx`, `axum`, and `async-trait` (moving `sqlx` out of `agent-core` cleanly strengthens R3 across the entire AI domain crate).
4. **R4 (Ledger Types Isolated to Chat Tools)**: Preserved inside `tantra-agent-desk::chat_tools` via module import policing (zero `tantra_ledger` imports in `tantra-agent-core`, `tantra-agent-llm`, `desk::trader_loop`, `desk::research`).

#### C. Cross-Language & Web Interoperability (L4–L6)

| Consumer Surface | Interop Mechanism After Consolidation | Concrete Benefit |
|---|---|---|
| **Python Wheel (`tantra-ffi-py`)** | Links `tantra-runtime-engine` + `tantra-runtime-api` + `tantra-market-compute` + `tantra-exec-paper` + `tantra-risk` + `tantra-ledger` directly via PyO3 + Arrow C-Stream `PyCapsule` (`Decimal128(38, 8)`). | Eliminates `axum`, `tower`, `http`, and `tantra-runtime-api-rest` from `maturin` builds; drastically reduces wheel binary size & link RAM. |
| **Python Ecosystem (`tantra-strategies`, `tantra-adapters`, `tantra-data`, `tantra-examples`)** | `tantra-strategies` programs solely against `tantra.Strategy`, `Decimal`, and `ExecutionPort`/`MarketDataPort` Python `@runtime_checkable Protocol`s backed by `tantra-ffi-py`. `tantra-data` shares the exact Lakehouse v3 Parquet/CAS layout with `tantra-market-store` using parameterized DuckDB `read_parquet($1)`. `tantra-adapters` remains cleanly separated behind L6 Python ACL boundaries. | Zero `isinstance(..., SimulatedContext)` branches; byte-identical research-paper-live parity via `paper_golden.json` + Arrow vectors. |
| **Web Workstation (`tantra-ui-web` Next.js + Dockview)** | Consumes OpenAPI 3.1 + TS types generated by `tantra-ffi-codegen` from `tantra-runtime-api` + `tantra-core`, plus client-side indicators/charts/paper execution from `tantra-ui-wasm` (WASM-clean L1 crates + `tantra-ui-core`). | Clear boundary between BFF HTTP/WS proxy routes (`tantra-runtime-server`) and client-side deterministic WASM compute (`tantra-ui-wasm`), sharing identical `--color-*`/`--dv-*` scene primitives. |

---

## 6. Workspace Architectural Fitness Gate (`tos-transfer-object-architectural-testing` Equivalent)

Borrowing Thinkorswim's `tos-transfer-object-architectural-testing` pattern and scaling `tantra-agent`'s `dependency_rules.rs` across the entire superproject, create a root integration test package (or root verification script + workspace test binary run in CI) operating on `cargo metadata --format-version 1 --no-deps` and source scans:

| Gate ID | Enforced Invariant | Failure Condition |
|---|---|---|
| **A1 — Strict L0–L6 Tier DAG** | Dependencies flow strictly `L5 → L4 → L3 → L2 → L1 → L0`; zero cross-workspace cycles or upward edges. | Any L1 crate depending on L2/L3 (e.g., `market-store → agent-*`); any lateral cycle between L1 siblings (`market-compute ↔ ledger`); `runtime-api → agent-desk`. |
| **A2 — Zero-I/O & `wasm32` Purity** | `tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market-compute`, `tantra-exec-paper`, `tantra-agent-core`, `tantra-ui-core` contain zero async network/DB runtime deps and zero wall-clock calls. | Presence of `tokio`, `reqwest`, `sqlx`, `axum`, `std::fs`, `Utc::now()`, `SystemTime::now()`, or `Instant::now()` in non-dev `[dependencies]` / `src/`. |
| **A3 — Hexagonal Connector Isolation** | `tantra-market-feeds` and `tantra-exec-brokers` mirror StockSharp `Connectors`: pure wire adapters only. | Imports of `tantra-ledger`, `tantra-runtime-*`, `tantra-agent-*`, or `axum` in `[dependencies]`. |
| **A4 — Delivery & FFI Boundary Purity** | `tantra-ffi-py`, `tantra-runtime-engine`, and `tantra-runtime-api` stay free of web server delivery frameworks. | Presence of `axum`, `tower`, or `tantra-runtime-server` in non-dev `[dependencies]` of `ffi-py`, `runtime-engine`, or `runtime-api`. |
| **A5 — Agent Rules R1–R4 Preservation** | Preserves R1–R4 inside the `13 → 3` consolidated `tantra-agent`. | Cross-module `use crate::chat` ↔ `crate::trader_loop` inside `tantra-agent-desk`; `tantra_ledger` outside `desk::chat_tools`. |
| **A6 — Governance & Safety Hygiene** | Enforces Zero-Floats, Parallel `tests/`, Bounded Channels, and Fail-Closed Auth invariants. | `#[cfg(test)] mod tests` or `#[test]` in `src/**/*.rs`; `mpsc::unbounded_channel` in actors/feeds; `f32`/`f64` in financial DTOs/domains. |

---

## 7. Phased Execution Roadmap

Each phase preserves green builds (`cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make test`, `make prod`) before advancing:

### Phase 0 — Architectural Fitness Harness & Immediate DAG Repairs (**DONE 2026-12-09**)
1. **DONE** — Introduced the workspace **Architectural Fitness Harness** (`scripts/fitness/check_fitness.py`, Gates `A1–A6`, `19` pytest cases; `56b939e`) and pruned stale allowlist entries (`scripts/fitness/allowlist.toml`: `A1–A6: 0 violations`, `packages=44 -> OK`).
2. **DONE** — Broke **L2 → L3** (`tantra-market-store → tantra-agent-analytics`): moved `PerformanceSummary` DTO into `tantra-core` (`0e548b7`), leaving `tantra-agent-analytics` downstream (`tantra-market 6a92af6`).
3. **DONE** — Broke **L1 lateral edge** (`tantra-market-finance → tantra-ledger`): moved canonical `segments`/`statutory` into `tantra-core::india_charges` (`95d84db`, gap `0016` closed `4bd751e`), switched `tantra-market-compute` off `tantra-ledger` (`cf7ab8e`).
4. **DONE** — Removed `axum` from `tantra-exec-zerodha` `[dependencies]` (bounded Tokio HTTP/1.1 `PostbackListener`; `axum` dev-only for loopback broker mock tests) and dropped `tantra-agent-chat-tools` from `tantra-runtime-api` (`axum` dev-only).

### Phase 1 — Pure L0/L1 Separation (`tantra-core`, `tantra-market-compute`, `tantra-exec-paper`) (**DONE 2026-12-09**)
1. **DONE** — Extracted `trade_plan.rs`, `screener.rs`, and `dossier.rs` (`2,780 LOC`) out of `tantra-core` into the new `tantra-research` crate (inside the `tantra-core` workspace; deps: `tantra-core` only), not `tantra-runtime-api`/`tantra-agent-core` as originally drafted (`tantra-core 5b298a5`, schema v21; `tantra-agent` and `tantra-runtime` retargeted, runtime golden vectors refreshed for canonical decimal wire; ledger/risk/market/exec already depend on it).
2. **DONE** — Added segregated ISP traits (`SessionStorePort`, `OrderCorrelationPort`, `ExecutionPort`, `MarketDataPort`, `SubscriptionPort`, `Clock`) to `tantra-core::ports` (`f49252e`).
3. **DONE** — Created **`tantra-market-compute`** (L1, `wasm32`-clean; `tantra-market d264471`) absorbing `tantra-market-indicators` and `tantra-market-finance`. Also dropped `uuid` `"v4"` from `tantra-ledger` so L1 (`tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market-compute`, `tantra-exec-paper`) compiles cleanly on `wasm32-unknown-unknown`.
   - **1.3b resolved: no move; follow-up redesign optional.** `OrderBookModel`, `OptionChainsBuilder`, and `Schedule` do not exist in `tantra-market` (nothing to move). `CoalescingTickBuffer` stays in `tantra-market-core` because it is tokio-async (mpsc + async Mutex); moving it needs a sync, tokio-free redesign.
4. **DONE** — Decoupled **`tantra-exec-paper`** from `tantra-exec-core`: it depends on `tantra-exec-core` only behind the optional feature `broker-adapter` (exec `05e3dbd`, test `no_exec_core_dependency_tests.rs`), absent from the default graph. It still depends on `tantra-risk`, `tantra-ledger`, and `tantra-research` (so not solely `tantra-core`); removing the `tantra-ledger` edge is an optional follow-up.

### Phase 2 — L2 Execution & Feed Adapter Consolidation (`14 → 6` in Market + Exec)
1. Fold `tantra-exec-{core,auth,router,audit}` into **`tantra-exec`** organized as StockSharp-inspired composable decorators (`RateLimited` → `FreezeSlicer` → `RiskGated` → `AuditedWAL` → `ResilientRouter`).
2. Fold `tantra-exec-{zerodha,upstox,angelone}` into **`tantra-exec-brokers`** with `features = ["zerodha", "upstox", "angelone"]`.
3. Rename the remaining async WebSocket/HTTP portion of `tantra-market-core` + absorb `tantra-market-{zerodha,dhan}` into **`tantra-market-feeds`** with `features = ["zerodha", "dhan"]`.

### Phase 3 — L3A `tantra-agent` Consolidation (`13 → 3`) & Persistence Decoupling
1. Retarget `tantra-runtime-persistence` onto L0 `SessionStorePort` and `OrderCorrelationPort`, removing its `tantra-agent-core` and `tantra-exec-core` dependencies.
2. Consolidate pure agent crates (`core` minus `sqlx`, `tools`, `analytics`, `genetic`, narrative `report` builders) into **`tantra-agent-core`** (Zero-I/O).
3. Merge `llm` + `replay` into **`tantra-agent-llm`**.
4. Merge `chat`, `chat-tools`, `research`, `trader-loop`, `mcp`, `acp` into **`tantra-agent-desk`** behind feature flags + module-boundary fitness checks (preserving Rules R1–R4).

### Phase 4 — L3B `tantra-runtime` Decomposition (`8 → 4`)
1. Extract the ~15–20k LOC of pure non-HTTP use-case logic out of `tantra-runtime-api-rest` (`experimental_analysis`, `strategy_loop`, `portfolio_valuation`, `reports`, `options_chain`, `trade_journal`, `dossiers`) into **`tantra-runtime-engine`**, absorbing `actors`, `strategy`, `backtest`, `jobs`, and `testing` into a single live/paper/backtest parity engine.
2. Rename and slim `tantra-runtime-api-rest` into **`tantra-runtime-server`** (~8k LOC): thin Axum REST/WS handlers, fail-closed `auth_middleware`, CORS/rate-limiting, and Composition Root wiring `engine`, `agent-desk`, `exec-brokers`, and `market-feeds`.
3. Update `tantra-runtime-api` to re-export `tantra-research` `trade_plan`/`screener`/`dossier` in its OpenAPI 3.1 contracts (`zero` agent dependencies).

### Phase 5 — L4 `tantra-ffi` & L5 `tantra-ui` Rationalization
1. Retarget **`tantra-ffi-py`** onto `tantra-runtime-engine` + `tantra-runtime-api` + L0/L1 crates, removing `tantra-runtime-api-rest`, `axum`, `tower`, and `http` from `tantra-ffi-py/Cargo.toml`. Verify `maturin develop --profile prod` + Python `pytest`.
2. Rename `tantra-ui-api-wasm` → **`tantra-ui-wasm`** and verify `wasm-pack` / `tantra-ui-web` build + Vitest.
3. Merge `tantra-cli` + `tantra-tui` into **`tantra-app`** (`features = ["tui", "serve"]`), ensuring CLI/TUI do not pull Axum unless `--features serve` is enabled.

### Phase 6 — Governance Closure & Verification Matrix
1. Remove any temporary Phase 0 architectural fitness allowlists so Gates `A1–A6` pass unconditionally.
2. Run the full workspace verification matrix:
   - Rust (all 9 workspaces): `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `cargo check --target wasm32-unknown-unknown` (L0/L1/WASM crates), `make test`, `make prod`.
   - Python (`tantra-ffi`, `tantra-strategies`, `tantra-adapters`, `tantra-data`): `maturin develop --profile prod`, `ruff check . && ruff format --check .`, `mypy --strict`, `pytest -v`.
   - Web (`tantra-ui-web`): `npx tsc --noEmit`, `npm run lint`, `npx vitest run`, `npm run build`.
   - Docs (`tantra-docs`): `mkdocs build --strict`.
3. Update [`docs/design/architecture.md`](../design/architecture.md), [`docs/design/0001-crate-topology-audit-and-target.md`](../design/0001-crate-topology-audit-and-target.md), and `.agents/AGENTS.md` to reflect the **21-crate taxonomy**, and retire Plan `0026` to `Implemented Plans` in [`docs/plans/README.md`](README.md) per `.agents/rules/gap-tracking.md`.
