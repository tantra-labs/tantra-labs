# 0025 — Crate Consolidation & Boundary Rationalization (72 → 45 Crates)

**Status**: In Progress — **Phases 0–5 Complete (Tier A + Phase 5, 2026-12-01..02; 72 → 50 Crates)**; Phase 6 (Retire 6 Zero-Consumer Umbrella Facades) Ready  
**Scope**: All 9 Rust workspaces (`tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market`, `tantra-exec`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`) + `tantra-ui-web/wasm/tantra-ui-web-wasm` (72 Rust crates baseline)  
**Predecessor**: Plan `0003` & ADR [`docs/design/0001-crate-topology-audit-and-target.md`](../design/0001-crate-topology-audit-and-target.md) (removed 12 empty stubs; pinned §4.2 facade convention)  
**Sequenced With**: Plan [`0019`](0019-codebase-audit-refactoring-unification-and-wiring.md) (`P2.2`, `P4.1`, `P4.2`, `P5.3`), Plan [`0021`](0021-workspace-design-review-2026-11.md), and Plan [`0024`](0024-autonomous-portfolio-aware-verifiable-research-platform.md)  
**Governance References**: [`.agents/rules/architecture-and-coupling.md`](../../.agents/rules/architecture-and-coupling.md), [`.agents/rules/interface-first-and-modularity.md`](../../.agents/rules/interface-first-and-modularity.md), [`.agents/rules/testing-and-verification.md`](../../.agents/rules/testing-and-verification.md), [`.agents/rules/build-discipline.md`](../../.agents/rules/build-discipline.md), [`.agents/checklists/design-review.md`](../../.agents/checklists/design-review.md).

---

## 0. Executive Summary & Objective

Plan `0003` (2026-11-13) eliminated 12 empty 1-line stub/shim crates while adding 5 repo-named umbrella facades, leaving the workspace at **72 Rust crates** across 9 Cargo workspaces + `tantra-ui-web-wasm`. Direct inspection of all 72 `Cargo.toml` manifests, `src/` trees, reverse-dependency edges, feature sets, and target constraints shows that **15 to 28 crates** can be consolidated into cohesive Rust modules **without** weakening:
- Strict downward L0–L6 Tier DAG coupling,
- Agent Tier Rules `R1`–`R4` (`tantra-agent-chat/tests/dependency_rules.rs`),
- Domain aggregate encapsulation (`pub(super)` / module-private internals),
- Zero-I/O, Zero-Clock, and Zero-Floats (`rust_decimal::Decimal`) purity,
- `wasm32-unknown-unknown` portability, or
- Hexagonal concrete-adapter isolation (`BrokerExecutor`, `MarketFeed`).

The plan splits consolidation into two independently executable tiers so adopters can stop after **Tier A** or proceed through **Tier B**:
1. **Tier A — Zero-Tradeoff Intra-Context Consolidations (`Phases 0–4`: `72 → 57`, −15 crates achieved)**: Folds micro-crates that share the *exact* same bounded context, DAG tier, `wasm32`/I/O profile, and external dependency footprint into parent crates as submodules, while keeping all current ADRs intact.
2. **Tier B — Cohesive Domain Unification & Umbrella-Facade Retirement (`Phases 5–6`: `57 → 44`, −13 crates)**: Unifies pure L1 `tantra-ledger` (`6 → 1` crate, matching single-crate `tantra-core` and `tantra-risk`), merges adjacent L2 pre-broker execution stages (`router` + `slicer`), feature-gates `tantra-runtime-client` onto `tantra-runtime-api`, and revises ADR `0001 §4.2` to retire the **6 zero-consumer umbrella facade crates** that currently bundle pure domain/WASM code together with concrete I/O adapters.

---

## 1. Context, Architectural Criteria & Verified Inventory

### 1.1 Decision Criterion: When Does a Module Justify Its Own Cargo Crate?

Within `tantra-labs`, a standalone Cargo crate is architecturally justified **if and only if** it enforces at least one physical boundary that a Rust `mod` cannot enforce alone:

| Boundary Kind | What the Crate Boundary Enforces | Canonical Examples |
|---|---|---|
| **1. Tier / DAG / Policy Gate** | Prevents upward/sideways edges across L0–L5 or enforces CI-tested crate graph rules (`R1`–`R4`) | `tantra-core` (L0) vs `tantra-risk` (L1); `tantra-agent-chat` (ledger-free) vs `tantra-agent-chat-tools` (sole `tantra-ledger` edge under `R4`) |
| **2. Purity / Targetability Gate** | Isolates `Zero-I/O` and `wasm32-unknown-unknown` code from `tokio` (`net`/`rt-multi-thread`), `reqwest`, `sqlx`, `axum`, `arrow`/`parquet`, or OS `keyring` | `tantra-exec-core` + `tantra-exec-paper` (`wasm32`-trimmed `tokio`) vs `tantra-exec-router` / broker crates; `tantra-ui-core` (`wasm32`) vs `tantra-tui` (`ratatui`/`tokio`) |
| **3. Hexagonal Vendor Isolation** | Prevents domain/strategy code or unrelated broker deployments from linking concrete vendor stacks | `tantra-exec-zerodha` (`axum` OAuth callback), `tantra-exec-angelone`, `tantra-exec-upstox`, `tantra-market-dhan`, `tantra-market-zerodha` |
| **4. Artifact / Link-Memory Gate** | Separates `cdylib` FFI/WASM artifacts, standalone Python-free CLI tools, or shields fast test binaries from heavy LTO servers | `tantra-ffi-py` (`pyo3` `cdylib`) vs `tantra-ffi-codegen` (pure `schemars` CLI); `tantra-tui` (fast tests) vs `tantra-cli` (links 32k-LOC `tantra-runtime-api-rest`) |

Whenever two crates share **the same repository, the same DAG tier, the same `wasm32`/Zero-I/O profile, and identical external dependencies**, keeping them as separate Cargo compilation units incurs repeated proc-macro/`serde` monomorphization, cross-crate orphan-rule friction, and `Cargo.toml` churn with **zero modularity gain**.

### 1.2 Baseline vs. Target Crate Count by Workspace

| Tier | Workspace | Current Crates | After Tier A (`Ph0–4`, Verified) | After Tier A + B (`Ph 0–6`) | Net Delta |
|---|---|---:|---:|---:|---:|
| **L0** | `tantra-core` | 1 | 1 | 1 | 0 |
| **L1** | `tantra-risk` | 1 | 1 | 1 | 0 |
| **L1** | `tantra-ledger` | 6 | 6 | **1** | **−5** |
| **L2** | `tantra-market` | 10 | **7** | **6** | **−4** |
| **L2** | `tantra-exec` | 10 | 10 | **8** | **−2** |
| **L3** | `tantra-agent` | 18 | **14** | **13** *(or **12** w/ `0019 P4.2`)* | **−5** *(to −6)* |
| **L3** | `tantra-runtime` | 12 | **10** | **8** | **−4** |
| **L4** | `tantra-ffi` | 3 | 3 | **2** | **−1** |
| **L5** | `tantra-ui` + `tantra-ui-web-wasm` | 10 + 1 | **5** | **4** | **−7** |
| | **Total Rust Crates** | **72** | **57 (−15)** | **44 (−28)** | **−28 (−38.9%)** |

```mermaid
flowchart LR
    P0["Phase 0\nDependency Hygiene\n(0 crates, pre-gate)"] --> P1["Phase 1 (Tier A)\ntantra-market\n10 → 7 (−3)"]
    P1 --> P2["Phase 2 (Tier A)\ntantra-agent\n18 → 14 (−4)"]
    P2 --> P3["Phase 3 (Tier A)\ntantra-runtime\n12 → 10 (−2)"]
    P3 --> P4["Phase 4 (Tier A)\ntantra-ui + wasm\n11 → 5 (−6)"]
    P4 --> P5["Phase 5 (Tier B)\nledger, exec, runtime-api\n57 → 50 (−7)"]
    P5 --> P6["Phase 6 (Tier B)\nRetire 6 Unused Facades\n50 → 44 (−6)"]
```

---

## 2. Component Specifications & Phases

### Phase 0 — Dependency Hygiene Prerequisites (0 Crate Delta; Pre-Consolidation Gate) — **✅ Complete (2026-12-01)**
**Complexity**: `1 / 5` · **Risk**: Very Low

| ID | Target | Action | Rationale | Status |
|---|---|---|---|---|
| **P0.1** | `tantra-runtime/crates/tantra-runtime-api-rest/Cargo.toml` | Move `tantra-runtime-testing` from `[dependencies]` to `[dev-dependencies]` | Verified across all `.rs` files: `tantra_runtime_testing` is referenced exclusively in `tantra-runtime-api-rest/tests/orders_gateway.rs` (zero `src/` hits). Drops `tempfile`, `arrow`, `parquet`, and mock brokers from the production REST binary graph. | ✅ Done (`make prod`, `clippy -D warnings`, `orders_gateway` 2/2 passed) |
| **P0.2** | `tantra-runtime/crates/tantra-runtime-enhancer/Cargo.toml` | Remove unused `tantra-runtime-actors` from `[dependencies]` | Verified across all 8 files in `tantra-runtime-enhancer/src/`: `tantra_runtime_actors` has **0 imports**. Removing the dead edge drops transitive `axum` and `tantra-runtime-persistence` (`sqlx`) before Phase 3 merges `enhancer` into `backtest`. | ✅ Done (`make prod`, `clippy -D warnings`, `tantra-runtime-enhancer` `unit_tests` passed) |

---

### Phase 1 (Tier A) — `tantra-market` Pure Compute Consolidation (`10 → 7`, −3 Crates) — **✅ Complete (2026-12-01)**

**Done**: `tantra-market` `115e40e` (+ docs `9f8f9b3`), `tantra-runtime` `9e6cfeb`, `tantra-agent` `f2aae91`. `pricing` is gated on `tantra-market-finance`'s `india` feature (it needs the F&O grammar). `--no-default-features` builds of `tantra-market-finance` were already broken before this phase (`studies` imports `india` without a gate); that is not fixed here.
**Complexity**: `2 / 5` · **Risk**: Low · **Invariants**: 100% Zero-I/O, Zero-Clock, `wasm32-unknown-unknown` preserved

| ID | Source Crate(s) | Destination Module | Verified Evidence & Design |
|---|---|---|---|
| **P1.1** | `tantra-market-pricing` (2 files, 944 LOC) | `tantra-market-finance::pricing` | `pricing` already depends on `tantra-core` + `tantra-market-finance` and adds zero external crates (`rust_decimal_macros` only). Both downstream consumers (`tantra-market` facade and `tantra-runtime-api-rest`) already depend on `tantra-market-finance`. |
| **P1.2** | `tantra-market-normalizer` (1 file, 471 LOC) | `tantra-market-finance::normalizer` | Pure Zero-I/O corporate-action split/bonus adjustment and symbol mapping (`tantra-core`, `chrono`, `csv`, `rust_decimal`, `serde`, `thiserror`). Co-locates corporate-action normalization alongside `tantra-market-finance` calendars and market schedules (`csv` gated or direct, pure Rust / `wasm32`-safe). |
| **P1.3** | `tantra-market-signals` (14 files, 1,732 LOC) | `tantra-market-indicators::signals` | `signals` depends *solely* on `tantra-core` + `tantra-market-indicators` (`chrono`, `rust_decimal`, `serde`, `serde_json`, `thiserror`), contains zero I/O, is `wasm32`-safe, and has zero external crate consumers (`used_by = [tantra-market]`). |

**Post-Phase 1 `tantra-market` layout (7 crates)**: `tantra-market-indicators` (incl. `signals`), `tantra-market-finance` (incl. `pricing`, `normalizer`), `tantra-market-core` (WS traits + coalescer), `tantra-market-dhan`, `tantra-market-zerodha`, `tantra-market-store` (Arrow/Parquet lakehouse), plus `tantra-market` facade (until Phase 6).

---

### Phase 2 (Tier A) — `tantra-agent` Pure Module Consolidation (`18 → 14`, −4 Crates) — **✅ Complete (2026-12-01)**

**Done**: `tantra-agent` `c0f767a`, `tantra-runtime` `1f4107b`, `tantra-ui` `b26dc04` (dead `tantra-agent-prompt` workspace entry), plus doc pointers in `tantra-docs` `6c8ae00`, `tantra-ffi` `32ad59c`, `tantra-examples` `e25f977`. The real result is `18 → 14` (−4), not −3: P2.3 folds two crates, and the `15` target counted them as one. The legacy duplicate `PromptTemplate` in `tantra-agent-prompt` was dropped in favour of `tantra-agent-core`'s identical-but-larger one. fmt, clippy `-D warnings`, the Agent Coupling Gate, tests for core/tools/analytics/mcp/chat/trader-loop/`tantra-agent`, and `make prod` (agent + runtime + ui) are green.
**Complexity**: `2 / 5` · **Risk**: Low · **Invariants**: Agent Rules `R1`–`R4` (`dependency_rules.rs`) 100% preserved

| ID | Source Crate(s) | Destination Module | Verified Evidence & Design |
|---|---|---|---|
| **P2.1** | `tantra-agent-prompt` (3 files, 953 LOC) | `tantra-agent-core::prompt` | `prompt` depends *only* on `tantra-agent-core`, `chrono`, and `serde`. Every consumer (`tantra-agent`, `tantra-agent-chat`, `tantra-agent-mcp`, `tantra-agent-trader-loop`) **already** depends on `tantra-agent-core`. Adds zero external dependencies. |
| **P2.2** | `tantra-agent-plugins` (1 file, 144 LOC) | `tantra-agent-tools::plugins` | `plugins` (`PluginManifest`, `PluginRegistry`) and `tools` (`AgentTool`, `ToolRegistry`, 244 LOC) share the **exact** same pure dependency set (`tantra-core`, `serde`, `thiserror` — zero `tokio`, `async-trait`, `reqwest`, `sqlx`). Preserves Rule `R3` in `tantra-agent-chat/tests/dependency_rules.rs` without modification. |
| **P2.3** | `tantra-agent-forecast` (9 files, 1,855 LOC) + `tantra-agent-panel` (8 files, 1,277 LOC) | `tantra-agent-analytics::{forecast, panel}` | `forecast` (ARIMA/ETS/Theta/TBATS/GBDT) and `panel` (Fixed/Random Effects, Fama-MacBeth, GMM) share identical pure `Decimal` dependencies (`tantra-core`, `rust_decimal`, `serde`, `serde_json`, `thiserror`). *Note*: Once Plan `0019 P4.2` migrates L0 statistical primitives to `tantra-core::analytics`, the remaining L3 econometric/forecasting modules stay consolidated in this single crate (yielding an extra `−1` if `analytics` itself was otherwise slated to stay as a shim). |

---

### Phase 3 (Tier A) — `tantra-runtime` Config & Enhancer Consolidation (`12 → 10`, −2 Crates) — **✅ Complete (2026-12-02)**

**Done**: `tantra-runtime` `6bbf0a5`, `tantra-agent` `fc3cbd1`. Folded `tantra-runtime-config` into `tantra-runtime-strategy::config` (and dropped the unused `tantra-runtime-config` dep from `tantra-runtime-testing`), and folded `tantra-runtime-enhancer` into `tantra-runtime-backtest::enhancer` (adding `rand`, `rand_distr`, `rayon`, `statrs` to `backtest`). Re-exported `config` and `enhancer` on the `tantra-runtime` facade until Phase 6. Verified with `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `tantra-runtime-strategy`, `tantra-runtime-backtest`, `tantra-runtime-api`, `tantra-runtime-testing`, `tantra-runtime`, `tantra-runtime-api-rest` (`bootstrap`, `rest_backtest_l2`, `rest_backtest_l2_parquet`), `make prod` (`tantra-runtime` + `tantra-agent`), `tantra-agent-chat` `dependency_rules`, and `cargo check --workspace --profile prod` (`tantra-agent`, `tantra-ffi`, `tantra-ui`).
**Complexity**: `2.5 / 5` · **Risk**: Low

| ID | Source Crate(s) | Destination Module | Verified Evidence & Design |
|---|---|---|---|
| **P3.1** | `tantra-runtime-config` (2 files, 348 LOC) | `tantra-runtime-strategy::config` | 100% of `tantra-runtime-config`'s dependencies (`tantra-core`, `tantra-risk`, `serde`, `serde_json`, `schemars`, `thiserror`, `toml`, `rust_decimal`) are already direct dependencies of `tantra-runtime-strategy`. Eliminates the `strategy → (dev) testing → config → strategy` dev-dependency triangle. |
| **P3.2** | `tantra-runtime-enhancer` (8 files, 3,460 LOC) | `tantra-runtime-backtest::enhancer` | After `P0.2` drops the unused `tantra-runtime-actors` dep, `enhancer` depends strictly on `tantra-core`, `tantra-risk`, `tantra-runtime-strategy`, and `tantra-runtime-backtest` — all already in `backtest`. Co-locates GA, Bayesian, Walk-Forward, and Monte-Carlo stress sweeps directly with the backtest engine they drive. |

---

### Phase 4 (Tier A) — `tantra-ui` & Browser WASM Consolidation (`11 → 5`, −6 Crates) — **✅ Complete (2026-12-02)**

**Done**: `tantra-ui` `fbe6bd6`, `tantra-ui-web` `30982b9`.
- **P4.1**: Folded `tantra-highlight`, `tantra-ui-charts`, `tantra-ui-assets`, and `tantra-ui-client` into `tantra-ui-core::{highlight, charts, assets, client}` and migrated their tests into `crates/tantra-ui-core/tests/` (zero inline `#[cfg(test)]`).
- **P4.2**: Extracted `paper`, `studio_ee`, `simulator`, and `system` view models into `tantra-ui-core` (and `run_embedded_paper_demo` into `tantra-ui-api-wasm::paper`), retired `tantra-ui-app`, and re-exported modules on `tantra-ui` facade until Phase 6.
- **P4.3**: Unified `tantra-ui-web/wasm/tantra-ui-web-wasm` into `tantra-ui/crates/tantra-ui-api-wasm` behind optional feature `browser` (`wasm-bindgen`/`js-sys`/`web-sys` + `charts` + `browser_bindings`), keeping `default = []` clean for native/CLI consumers (`rlib`, built as `--crate-type cdylib` for `wasm32` via `cargo rustc` in `tantra-ui-web`'s `npm run wasm:build` so `tantra-cli` `--profile prod` tests avoid `cdylib`/`panic=abort` filename collisions). Closed `tantra-ui-web` gap `0002` and deleted `tantra-ui-web/wasm/tantra-ui-web-wasm` and duplicate `pkg/` artifacts.
- **Verification**: `cargo fmt --check`, `make check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `cargo clippy -p tantra-ui-api-wasm --features browser --all-targets --profile prod -- -D warnings`, `cargo check --target wasm32-unknown-unknown -p tantra-ui-core`, `cargo check --target wasm32-unknown-unknown -p tantra-ui-api-wasm --features browser`, `make prod`, sequential `cargo test --profile prod` across `tantra-ui-api-wasm --features browser` (59 tests), `tantra-ui-core`, `tantra-tui`, `tantra-ui`, and all 10 `tantra-cli` integration suites + `--bin tantra` (128 tests); `tantra-ui-web`: `npm run wasm:build`, `npx tsc --noEmit`, `npm run lint`, `npm test` (251/251), `npm run build`, and `cmp -s` WASM/JS parity check all green.
**Complexity**: `3 / 5` · **Risk**: Moderate (coordinated with Plan `0019 P5.3`) · **Invariants**: `tantra-ui-core` remains 100% Zero-I/O & `wasm32-unknown-unknown`-compatible

| ID | Source Crate(s) | Destination | Verified Evidence & Design |
|---|---|---|---|
| **P4.1** | `tantra-highlight` (1 file, 544 LOC, 0 deps) + `tantra-ui-charts` (10 files, 1,349 LOC) + `tantra-ui-assets` (6 files, 673 LOC) + `tantra-ui-client` (3 files, 233 LOC) | `tantra-ui-core::{highlight, charts, assets, client}` (**−4 crates**) | `tantra-ui-core` *already* depends on `tantra-ui-charts`; `ui-assets` and `ui-client` *already* depend on `ui-core` and perform zero I/O (pure event/theme/chart view models); `highlight` has zero external dependencies. Preserves `wasm32-unknown-unknown` targetability on `tantra-ui-core`. |
| **P4.2** | `tantra-ui-app` (13 files, 2,138 LOC) | Import `paper`, `studio_ee`, `system`, `simulator` into `tantra-ui-core` / `tantra-tui`, then retire `tantra-ui-app` (**−1 crate**) | Executes Locked Decision 3 of Plan [`0019 §5.1`](0019-codebase-audit-refactoring-unification-and-wiring.md) (Leptos CSR shell superseded by `tantra-ui-web` Next.js + `tantra-tui` Ratatui). |
| **P4.3** | `tantra-ui-web/wasm/tantra-ui-web-wasm` (20 files, 1,649 LOC) + `tantra-ui/crates/tantra-ui-api-wasm` (11 files, 817 LOC) | Single canonical WASM crate (`tantra-ui-api-wasm`, `--features browser` + `cargo rustc --crate-type cdylib`, **−1 crate**) | Closes `tantra-ui-web` gap `0002` and Plan `0019 P5.3e`: unifies `wasm-bindgen` browser bindings (`web-sys` canvas/DOM optional feature for browser `cdylib`) with `tantra-exec-paper` / `tantra-ui-core` pure WASM compute. |

---

### Phase 5 (Tier B) — L1 `tantra-ledger` Unification, L2 Execution Pipeline & `runtime-api` Feature Gate (`57 → 50`, −7 Crates) — **✅ Complete (2026-12-02)**

**Done**: `tantra-ledger` `1631948`, `tantra-market` `e6fa36e`, `tantra-exec` `95fd78e`, `tantra-agent` `35a7e89`, `tantra-runtime` `1ed3517`, `tantra-ffi` `222df6c`, `tantra-ui` `cb55d99`.
- **P5.1 & `0019 P4.1`**: Relocated `Decimal` India `segments` & `statutory` cost schedules from `tantra-market-finance` into `tantra-ledger::journal` (removing the L1 → L2 DAG inversion, with `tantra-market-finance` re-exporting from `tantra-ledger`), unified all 6 ledger crates (`oms`, `portfolio`, `journal`, `allocation`, `performance`, facade) into single L1 crate `tantra-ledger`, consolidated all integration suites/benches under `crates/tantra-ledger/{tests,benches}`, and updated all L2–L5 consumers (`tantra-market`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`).
- **P5.2**: Folded `tantra-exec-slicer` into `tantra-exec-router::slicer` (`10 → 9` crates), preserving `wasm32`-clean `tantra-exec-core` + `tantra-exec-paper`.
- **P5.3**: Folded `tantra-runtime-client` into `tantra-runtime-api::client` behind `client = ["dep:reqwest"]` and `client-blocking = ["client", "reqwest/blocking"]` (`default = []`; `cargo tree` confirms `reqwest`-free default server graph), and switched `tantra-cli` / `tantra-tui` onto `tantra-runtime-api` (`features = ["client"]`).
- **Verification**: `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make prod`, `wasm32-unknown-unknown` check (`tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-exec-core`, `tantra-exec-paper`, `tantra-market-finance`, `tantra-ui-core`, `tantra-ui-api-wasm --features browser`), `tantra-ledger` (all 34 test suites + doctests), `tantra-exec` (all suites incl. `router`+`exec` 61 tests), `tantra-agent` (`dependency_rules` R1–R4 + 55 `chat-tools`/`tantra-agent` tests), `tantra-runtime` (`api --all-features` 51/51, `strategy+actors`, `backtest+testing` 57/57, `api-rest` 71 passed / 1 ignored), `tantra-ffi` (`maturin develop --profile prod`, `pytest` 544/544, `tantra-ffi-codegen` 5/5), and `tantra-ui` (`tantra-ui-core` + `tantra-tui` + doctests, plus sequential `tantra-cli` `--test dossier_cli_test` 3/3, `--test study_loop_test` 3/3, `--test live_scan_test` 4/4, and `--test unit_tests` 46/46 with `.venv` on `PATH`) all green.
**Complexity**: `3.5 / 5` · **Risk**: Moderate · **Prerequisite**: Plan `0019 P4.1` (removes illegal `tantra-ledger-journal → tantra-market-finance` L1→L2 edge)

| ID | Target Workspace | Consolidation | Crates Saved | Design & Encapsulation Guarantees |
|---|---|---|---:|---|
| **P5.1** | `tantra-ledger` | Unify `tantra-ledger-oms` (2,318L), `tantra-ledger-portfolio` (1,864L), `tantra-ledger-journal` (1,417L), `tantra-ledger-allocation` (2,980L), `tantra-ledger-performance` (1,938L), and `tantra-ledger` (631L) into **1 pure L1 crate `tantra-ledger`** (`11,148 LOC`, 21 files) | **−5** | Matches single-crate L0 `tantra-core` (10,927 LOC, 37 files) and L1 `tantra-risk` (4,468 LOC, 14 files). Once `0019 P4.1` lands, all 6 crates share identical Zero-I/O, Zero-Clock, Zero-Floats, `wasm32`-clean dependencies (`tantra-core`, `rust_decimal`, `chrono`, `serde`, `thiserror`, `sha2`, `uuid`, `schemars`). Expose `pub mod oms; pub mod portfolio; pub mod journal; pub mod allocation; pub mod performance; pub mod repository; pub mod sizing;` with private aggregate fields (`OrderStateMachine`, `Portfolio`, `DoubleEntryLedger`). Update `dependency_rules.rs` Rule `R4` (already checks `dep_name.starts_with("tantra-ledger")`). |
| **P5.2** | `tantra-exec` | Merge `tantra-exec-slicer` (6 files, 1,275 LOC) into `tantra-exec-router` (5 files, 940 LOC) as `tantra_exec_router::{slicer, router}` | **−1** | Both are adjacent L2 pre-broker orchestration stages (`Slicer → ResilientRouter → BrokerExecutor`), both use native `tokio` + `tantra-exec-core` + `tantra-risk`, and neither pulls `reqwest`/`tokio-tungstenite`/`keyring`. Kept **separate** from `tantra-exec-core` so `exec-core` + `exec-paper` retain their `wasm32`-safe trimmed `tokio` features. |
| **P5.3** | `tantra-runtime` | Fold `tantra-runtime-client` (1 file, 444 LOC) into `tantra-runtime-api::client` behind opt-in features `client = ["dep:reqwest"]` and `client-blocking = ["client", "reqwest/blocking"]` (`default = []`) | **−1** | With `default = []`, `tantra-runtime-api` stays 100% transport-agnostic and `reqwest`-free for `tantra-runtime-api-rest` (server), while the 3 client call sites in `tantra-cli` and `tantra-tui` enable `features = ["client"]`. |

---

### Phase 6 (Tier B) — ADR `0001 §4.2` Revision: Retire Zero-Consumer Umbrella Facades (`50 → 44`, −6 Crates)
**Complexity**: `2 / 5` · **Risk**: Low · **Prerequisite**: Plan `0019 P2.2` (deduplicates `tantra-agent` facade logic)

1. **Empirical Audit Finding**:
   - Across all `.rs` files in the entire monorepo, the 5 thin umbrella facades added in Plan `0003` Phase 4 have **zero production importers**:
     - `tantra-market` (13 LOC): 0 `src/` hits (1 test hit in `tantra-runtime-strategy/tests/runner_risk.rs`, trivially pointed at `tantra-market-indicators`/`finance`),
     - `tantra-exec` (15 LOC): 0 hits,
     - `tantra-runtime` (16 LOC): 0 hits,
     - `tantra-ffi` (8 LOC): 0 hits,
     - `tantra-ui` (19 LOC): 0 hits.
   - `tantra-agent` (802 LOC): 0 downstream importers; duplicates `audit.rs`, `parser.rs`, and `replayer.rs` from `tantra-agent-core` and `tantra-agent-replay`.
2. **Architectural Flaw of Umbrella Facades in Multi-Target / Hexagonal Repos**:
   - Importing `tantra-exec` transitively links concrete vendor brokers (`zerodha` + `axum`, `angelone`, `upstox`, `keyring`), violating `.agents/rules/architecture-and-coupling.md` §2.3 (*No Concrete Executors in Strategy / Domain Crates*).
   - Importing `tantra-market` or `tantra-ui` mixes `wasm32-unknown-unknown` compute crates with native-only `tokio`/`arrow`/`parquet`/`ratatui`/`clap` crates, breaking WASM builds.
   - `tantra-ffi` sits at L4 wrapping a Python `cdylib` (`tantra-ffi-py`) and a CLI binary (`tantra-ffi-codegen`) — no Rust consumer ever imports it.
3. **Action (−6 Crates)**:
   - Update [`docs/design/0001-crate-topology-audit-and-target.md`](../design/0001-crate-topology-audit-and-target.md) §4.2 (exercising the reverse option explicitly documented in lines 138–139) and [`.agents/rules/architecture-and-coupling.md`](../../.agents/rules/architecture-and-coupling.md) §2.4:
     - **Single-crate domain repos** (`tantra-core`, `tantra-risk`, and unified `tantra-ledger` after `P5.1`) naturally carry the repo name.
     - **Multi-crate workspaces** (`tantra-market`, `tantra-exec`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`) expose explicit boundary-scoped crates (`-core`, `-store`, `-paper`, `-api`, etc.) with **no** kitchen-sink umbrella crate.
   - Relocate `tantra-agent/src/memory/` into `tantra-agent-core::memory` (per `0019 P2.2`), delete duplicated `audit`/`parser`/`replayer` files, and remove the 6 unused facade crates (`tantra-market`, `tantra-exec`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`, `tantra-agent`).

---

## 3. Protected Boundaries (Explicit Do-Not-Merge Guardrails)

To preserve loose coupling, targetability, and build/test ergonomics, the following **44 target crates** are intentionally kept separate and **must not** be merged:

| Protected Boundary | Why Merging Is Forbidden |
|---|---|
| **`tantra-exec-core` & `tantra-exec-paper` vs `tantra-exec-router` / Brokers** | `tantra-exec-core` pins a `wasm32`-compatible subset of `tokio` (`rt`, `sync`, `time`, `io-util`, `macros` — **no** `net` or `rt-multi-thread`) specifically so `tantra-exec-paper` compiles to `wasm32-unknown-unknown` for browser paper trading. Merging `router` or broker crates into `exec-core` would break WASM builds. |
| **Per-Broker Adapters (`tantra-exec-{zerodha,upstox,angelone}`, `tantra-exec-auth`, `tantra-market-{dhan,zerodha}`)** | Preserves Hexagonal adapter isolation (`Arc<dyn BrokerExecutor>`, `Arc<dyn MarketFeed>`): `exec-zerodha` links `axum` for local OAuth callbacks, `exec-auth` links OS `keyring`, and strategy/actor crates must never link concrete broker drivers. |
| **`tantra-exec-audit` vs `tantra-exec-core`** | `tantra-exec-audit` links `arrow`, `parquet`, and `clap` (`tantra-audit-export` binary) and has zero `tantra-*` dependencies; keeping it isolated prevents `arrow`/`parquet`/`clap` bloat in `exec-core`. |
| **`tantra-agent-chat` vs `tantra-agent-chat-tools` vs `tantra-agent-trader-loop` vs `tantra-agent-tools`** | Enforces CI-verified Agent Rules `R2`–`R4` (`tantra-agent-chat/tests/dependency_rules.rs`): `chat-tools` is the *only* agent crate permitted to depend on `tantra-ledger`, keeping `tantra-agent-mcp` and `tantra-agent-chat` ledger-free (`R4`); `chat` and `trader-loop` stay mutually decoupled (`R2`); `agent-tools` stays `tokio`/`async-trait`-free (`R3`). |
| **`tantra-agent-report` vs `tantra-agent-research`** | `tantra-agent-report` (Typst/Markdown tearsheet generator) is synchronous and `tokio`/`reqwest`-free by default (`llm` is an optional feature), allowing `tantra-cli export` or pure callers to render reports without pulling the async `tantra-agent-research` loop. |
| **`tantra-tui` vs `tantra-cli`** | Although `tantra-cli` embeds `tantra-tui`, `tantra-tui` does **not** depend on the 32,226-LOC `tantra-runtime-api-rest` crate. Keeping `tantra-tui` separate avoids the 15 GiB LTO test-binary link bottleneck during `cargo test -p tantra-tui`. |
| **`tantra-runtime-testing` vs `tantra-runtime-strategy`** | `tantra-runtime-testing` pulls `arrow`, `parquet`, `tempfile`, and `tantra-market-core` (`tokio-tungstenite`). Keeping it as a dev-only crate preserves `tantra-runtime-strategy`'s Zero-I/O rule. |
| **`tantra-ffi-codegen` vs `tantra-ffi-py`** | `tantra-ffi-codegen` (`tantra-codegen` CLI) depends only on `tantra-core` + `schemars` + `serde_json` and runs in CI without `libpython`, `pyo3`, `arrow`, or `axum`, whereas `tantra-ffi-py` is the heavy PyO3 wheel `cdylib`. |

---

## 4. Migration Protocol, Test Discipline & Verification Gates

Every phase (`P0`–`P6`) must execute as an atomic per-repo (plus downstream consumer) slice adhering to the following protocol:

1. **Parallel Test Directory Preservation (`.agents/rules/testing-and-verification.md`)**:
   - Move `crates/<old-crate>/tests/*.rs` into `crates/<dest-crate>/tests/<submod>_*.rs` (updating imports from `use tantra_<old>::...` to `use tantra_<dest>::<submod>::...`).
   - **Zero inline `#[test]` or `#[cfg(test)]` blocks** may be introduced in `src/**/*.rs` (`grep -rn "cfg(test)" */src */crates/*/src` must remain `0`).
2. **Public Path Compatibility During Cross-Repo Moves**:
   - Update `[workspace.dependencies]` in the owning repo's root `Cargo.toml` and in any downstream repo (`tantra-runtime`, `tantra-ffi`, `tantra-ui`) in the same batch; leave zero dead path entries or legacy crate aliases.
3. **Mandatory Verification Matrix per Phase (`.agents/rules/build-discipline.md` & `.agents/checklists/pre-commit-gate.md`)**:
   - Format & Lint: `cargo fmt --check` and `cargo clippy --workspace --all-targets --profile prod -- -D warnings`.
   - Prod Build: `make check` and `make prod` (canonical `target/prod` profile — never bare `cargo build` or `--release`).
   - Sequential Test Execution: Run moved and affected integration test binaries sequentially (`cargo test -p <crate> --test <bin> --profile prod`) to avoid 15 GiB LTO link contention.
   - WASM Portability Gate (Phases 1, 4, 5):
     ```bash
     cargo check --target wasm32-unknown-unknown -p tantra-core -p tantra-ledger -p tantra-market-indicators -p tantra-market-finance -p tantra-exec-paper -p tantra-ui-core
     ```
   - Agent Coupling Gate (Phases 2, 5, 6):
     ```bash
     cargo test -p tantra-agent-chat --test dependency_rules --profile prod
     ```
   - Web & Wheel Consumers (Phase 4, 5, 6):
     - `tantra-ffi`: `cargo check --workspace --profile prod && maturin develop --profile prod && pytest -q`
     - `tantra-ui-web`: `npx tsc --noEmit && npm run lint && npm test && npm run build`
4. **Closure & Cleanup (`.agents/rules/gap-tracking.md §4`)**:
   - Upon completing Phases `P0`–`P6`, remove this active plan file from `docs/plans/`, record it under `## Implemented Plans` in `docs/plans/README.md` with closing commit SHAs, and trim `.agents/HANDOFF.md` in the same commit.
