---
paths: ["**/*.rs","**/Cargo.toml","**/Makefile"]
---
# Architecture & Coupling (binding)
Tier DAG, dependencies flow down: L0 `tantra-core` (foundational crates only: rust_decimal, chrono, serde, schemars, thiserror); L1 risk, ledger -> L0; L2 market, exec -> L0-L1; L3 agent, runtime -> L0-L2 (+R1-R4); L4 ffi -> L0-L3; L5 ui, ui-web -> L0-L4 via API/WASM contracts or HTTP/WS clients; L6 strategies, adapters, data, examples, docs -> L4 (`tantra` wheel) or documented public HTTP/WS APIs.

Hard bans:
1. No cycles, no upward edges (market-store must not use agent-analytics; ledger must not use market-finance). Shared DTOs go in `tantra-core` or an L1 port trait.
2. Agent rules (CI `tantra-agent-chat/tests/dependency_rules.rs`; never weaken): R1 no `tantra-agent-*` dep on `tantra-runtime-*`/`-exec-*`/`-market-*`; R2 `agent-chat`(+`chat-tools`) and `agent-trader-loop` stay decoupled; R3 `agent-tools` never uses tokio/async-trait/reqwest/sqlx; R4 only `agent-chat-tools` may use `tantra-ledger` (MCP wiring needing allocation/pricing belongs in `tantra-runtime`).
3. No concrete executors in strategy/domain crates: inject `Arc<dyn BrokerExecutor>`/`ExecutionGateway` from the composition root.
4. Boundary-scoped crates: single-crate domain repos carry the repo name; multi-crate workspaces expose `-core`/`-store`/`-paper`/`-api`. No umbrella facade mixing brokers/native I/O with pure/wasm32 crates; no stub crates or re-export shims downstream.
5. UI<->backend contracts are versioned (`/v1`,`/v2` REST + WS) and derived from `tantra-core`/`tantra-runtime-api` schemas, never ad-hoc endpoints. Rust CLIs never shell out to generated Python for backtests; call `tantra-runtime`/`tantra-ffi` directly.
