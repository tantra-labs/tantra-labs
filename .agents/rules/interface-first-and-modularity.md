# Rule: Interface-First Design & Modularity (binding)
Binding for every orchestrator, subagent and PR in all `tantra-labs` repos.

## 1. Interfaces first
1. **Ports before implementations**: Rust object-safe `trait`s in `tantra-core/src/ports.rs` or crate-local `ports` modules, injected as `Arc<dyn Trait>`/generics at composition roots (`bootstrap.rs`, `supervisor.rs`); Python `@runtime_checkable Protocol`/ABC (`HttpTransport`, `WebSocketTransport`, `Adapter`, `StrategyContext`).
2. **No concrete types across interfaces**: never `isinstance(ctx, SimulatedContext)` or downcast trait objects; add the capability to the Protocol/trait. Don't bind `AppState` solely to concrete fs/in-memory stores; put stores behind repository traits.
3. **Typed errors**: ports return enums (`BrokerError`, `PortError`, `ReaderError`), never `Result<_, String>`. Missing upstream capability → `PortError::unavailable(...)` (plus a filed gap), never silent empty vectors/defaults.
4. **Sync/async boundary**: `tantra-core/src/ports.rs` stays synchronous and I/O-free; wrap async drivers at L2/L3. Don't fork `Order`/`OrderStatus`/`OrderType`/`RejectReason` locally unless isolated behind a documented versioned serializer.

## 2. Domain purity
1. **Zero I/O**: `tantra-core`, `tantra-ledger`, `tantra-risk`, `tantra-runtime-strategy`, `tantra-agent-tools` have no sockets, `std::fs`/`tokio::fs`, DB clients or `Runtime` creation. WS clients/reconnect loops live in feed/adapter crates.
2. **Zero clock**: domain engines, risk checks, routers, audit journals take explicit `DateTime<Utc>` from the caller; no `Utc::now()`/`SystemTime::now()`/`Instant::now()` in domain `src/`.
3. **Zero floats**: no `f32`/`f64`/Python `float` (nor `Decimal::to_f64()`) in prices, quantities, balances, positions, PnL, slippage, fees, charges, collars or margin. Use `rust_decimal::Decimal` / `decimal.Decimal` / Arrow `Decimal128(38, 8)`.
4. **WASM-targetable**: `tantra-core`, `tantra-market-indicators`, `tantra-ledger-portfolio`, `tantra-ui-core` compile to `wasm32-unknown-unknown`, with no OS threads/syscalls.
