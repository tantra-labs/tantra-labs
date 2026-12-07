# Rule: Architecture & Loose Coupling (binding)
Binding for every orchestrator, subagent and PR in all `tantra-labs` repos.

## 1. Tier DAG (dependencies flow down toward `tantra-core`)
| Tier | Repos | May depend on |
|---|---|---|
| L0 | `tantra-core` | foundational crates only (`rust_decimal`, `chrono`, `serde`, `schemars`, `thiserror`) |
| L1 | `tantra-risk`, `tantra-ledger` | L0 |
| L2 | `tantra-market`, `tantra-exec` | L0–L1 |
| L3 | `tantra-agent`, `tantra-runtime` | L0–L2 (+ Agent rules R1–R4) |
| L4 | `tantra-ffi` | L0–L3 |
| L5 | `tantra-ui`, `tantra-ui-web` | L0–L4 via API/WASM contracts or HTTP/WS clients |
| L6 | `tantra-strategies`, `tantra-adapters`, `tantra-data`, `tantra-examples`, `tantra-docs` | L4 (`tantra` wheel) or documented public HTTP/WS APIs |

## 2. Hard bans
1. **No cycles, no upward edges** (e.g. `tantra-market-store` must not use `tantra-agent-analytics`; `tantra-ledger` must not use `tantra-market-finance`). Shared DTOs go in `tantra-core` or an L1 port trait.
2. **Agent rules** (CI: `tantra-agent-chat/tests/dependency_rules.rs`; never weaken):
   R1 no `tantra-agent-*` dep on `tantra-runtime-*`/`-exec-*`/`-market-*`; R2 `agent-chat`(+`chat-tools`) and `agent-trader-loop` stay decoupled; R3 `agent-tools` never uses `tokio`/`async-trait`/`reqwest`/`sqlx`; R4 only `agent-chat-tools` may use `tantra-ledger` (MCP wiring needing allocation/pricing belongs in `tantra-runtime`).
3. **No concrete executors in strategy/domain crates**: inject `Arc<dyn BrokerExecutor>` / `ExecutionGateway` from the composition root (never `ZerodhaExecutor` in `tantra-runtime-strategy`).
4. **Boundary-scoped crates**: single-crate domain repos carry the repo name; multi-crate workspaces expose `-core`/`-store`/`-paper`/`-api` crates. No umbrella facade mixing brokers/native I/O with pure/`wasm32` crates; no stub crates or re-export shims downstream.
5. **Versioned UI↔backend contracts**: `tantra-ui-web`/`tantra-ui` use versioned REST (`/v1`,`/v2`) and WS contracts derived from `tantra-core`/`tantra-runtime-api` schemas, never ad-hoc endpoints. Rust CLIs never shell out to generated Python for backtests; call `tantra-runtime`/`tantra-ffi` directly.
