---
paths: ["**/*.rs","**/Cargo.toml","**/Makefile"]
---
# Interface-First & Modularity (binding)
## Interfaces
1. Ports before implementations: object-safe traits in `tantra-core/src/ports.rs` or crate-local `ports`, injected as `Arc<dyn Trait>`/generics at composition roots (`bootstrap.rs`, `supervisor.rs`); Python `@runtime_checkable Protocol`/ABC.
2. No concrete types across interfaces: no `isinstance(ctx, SimulatedContext)`, no downcasts; add the capability to the Protocol/trait. Don't bind `AppState` solely to concrete fs/in-memory stores; use repository traits.
3. Typed errors: ports return enums (`BrokerError`, `PortError`, `ReaderError`), never `Result<_, String>`. Missing upstream capability -> `PortError::unavailable(...)` plus a filed gap, never silent empties/defaults.
4. `ports.rs` stays synchronous and I/O-free; wrap async drivers at L2/L3. Don't fork `Order`/`OrderStatus`/`OrderType`/`RejectReason` locally unless behind a documented versioned serializer.
## Domain purity
1. Zero I/O in `tantra-core`, `tantra-ledger`, `tantra-risk`, `tantra-runtime-strategy`, `tantra-agent-tools`: no sockets, fs, DB clients, `Runtime` creation. WS clients/reconnect live in feed/adapter crates.
2. Zero clock: domain engines, risk, routers, audit journals take explicit `DateTime<Utc>`; no `Utc::now()`/`SystemTime::now()`/`Instant::now()` in domain `src/`.
3. Zero floats: no `f32`/`f64`/Python `float` (nor `Decimal::to_f64()`) in prices, quantities, balances, positions, PnL, slippage, fees, charges, collars, margin. Use `rust_decimal::Decimal`/`decimal.Decimal`/Arrow `Decimal128(38, 8)`.
4. WASM-targetable (`wasm32-unknown-unknown`, no OS threads/syscalls): `tantra-core`, `tantra-market-indicators`, `tantra-ledger-portfolio`, `tantra-ui-core`.
