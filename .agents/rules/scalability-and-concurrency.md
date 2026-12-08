---
paths: ["**/*.rs","**/Cargo.toml","**/Makefile"]
---
# Scalability & Concurrency (binding)
1. Bounded channels only: no `unbounded_channel` in WS clients, SSE, feeds, execution streams, actors. Use `mpsc::channel(cap)`/`broadcast::channel(cap)` with explicit `BackpressurePolicy` (`CoalesceLatest`, `DropNewest`, `DropOldest`, or structured 429).
2. Runtime purity: no blocking I/O on Tokio workers (sync `std::fs`, blocking SQLite/HTTP); use `tokio::fs`, buffered async audit channels, SQLx pools, or bounded `spawn_blocking`. No global `std::sync::Mutex<()>` (or `RwLock` held across file I/O) on request paths; use `tokio::sync`, `DashMap`, or transactional storage. No `Runtime::new()` + `block_on` in library/dispatch code; expose `async fn` or invert I/O.
3. Bounded memory: never `axum::body::to_bytes(body, usize::MAX)`; explicit cap (1-4 MiB typical). Bound per-socket subscribed sets, price caches, outbound queues; evict on disconnect. Next.js/BFF streaming proxies close upstream WebSockets and abort backend tasks in `cancel()`.
4. Restart-safe state: `OrderLedger`, `ApprovalQueue`, `TradingState` persist via `tantra-runtime-persistence` (SQLite WAL/PostgreSQL), never only in-memory.
5. Python boundary: long-lived strategies on isolated OS threads (`PythonStrategyActor`) with `CancellationToken` deadlines; release GIL (`py.detach`) for Rust batch work; tabular data crosses via Arrow C-Stream `PyCapsule`.
