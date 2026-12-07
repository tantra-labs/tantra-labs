# Rule: Scalability, Concurrency & Resource Bounds (binding)
Binding for every orchestrator, subagent and PR in all `tantra-labs` repos.

1. **Bounded channels only**: no `tokio::sync::mpsc::unbounded_channel` in WS clients, SSE, feeds, execution streams or actors. Use `mpsc::channel(cap)`/`broadcast::channel(cap)` with an explicit `BackpressurePolicy` (`CoalesceLatest`, `DropNewest`, `DropOldest`, or structured 429).
2. **Runtime purity**:
   - No blocking I/O on Tokio workers (Axum handlers, tasks, auth middleware): no sync `std::fs` metadata/read/write/`fsync`, no blocking SQLite/HTTP. Use `tokio::fs`, buffered async audit channels, SQLx pools, or `spawn_blocking` with bounded concurrency.
   - No global `std::sync::Mutex<()>` (or `RwLock` held across file I/O) on request paths; use `tokio::sync` locks, sharded/keyed state (`DashMap`) or transactional storage.
   - No `Runtime::new()` + `block_on` inside library/dispatch code (panics in async contexts); expose `async fn` or invert I/O to the caller.
3. **Bounded memory**: never `axum::body::to_bytes(body, usize::MAX)`, always an explicit cap (1–4 MiB typical). Bound per-socket subscribed sets, price caches and outbound queues; evict on disconnect. Next.js/BFF streaming proxies close upstream WebSockets and abort backend tasks in `cancel()`.
4. **Restart-safe state**: `OrderLedger`, `ApprovalQueue`, `TradingState` persist via `tantra-runtime-persistence` (SQLite WAL / PostgreSQL), never only in in-memory maps.
5. **Python boundary**: long-lived strategies run on isolated OS threads (`PythonStrategyActor`) with `CancellationToken` deadlines; release the GIL (`py.detach`) for Rust batch work; tabular market data crosses via Arrow C-Stream `PyCapsule`.
