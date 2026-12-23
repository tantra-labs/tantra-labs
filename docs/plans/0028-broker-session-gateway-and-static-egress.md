# 0028 — One broker session per key, fixed outgoing address, shared rate limits

**Status**: Draft (2026-12-23)
**Scope**: `tantra-core`, `tantra-exec`, `tantra-market`, `tantra-agent`, `tantra-runtime`, `tantra-ui`. Python adapters are already done (`0aae3ad`).
**Gap**: root 0027
**Parent**: plan 0027 step 7

## 0. Executive Summary & Objective

Brokers (Kite, Upstox, Angel) end the old session when a new login happens, and accept orders only from the IP registered for the API key. Today nothing owns the live session, nothing in Rust can pin its source address, and the rate limiters are per process. A second replica, a research script or a rolling deploy can log the trading session out in the middle of an order.

The plan is done when: one process at a time holds the session for a key (others are refused, not queued); every outgoing HTTP and WebSocket client in Rust can bind an address or go through a proxy; live mode refuses to start when its outgoing address is not the registered one; the ticker reconnects until told to stop; and two processes sharing a key share one rate budget.

Proposed signatures below are proposals. The reviewer of each phase may change them; the rules (ports before implementations, typed errors, no clock in `tantra-core`) may not change.

## 1. Context & Gaps Covered

Root gap 0027 is partly out of date. What the code has today (checked 2026-12-23):

| Gap says | Code says |
|---|---|
| Rate limiters are process-local and need a port | The port exists: `tantra-exec-core/src/ratelimit.rs` has `RateClock`, `RateLimitKey { broker, account_id, class }`, `RateLimitStore: Send + Sync` and `InMemoryRateLimitStore`. Only a shared (cross-process) store is missing |
| Ticker gives up at `ticker.rs:317-345` | Those lines moved. Reconnect config is at `tantra-exec-zerodha/src/ticker.rs:440-456` (`max_attempts: 8`, backoff 2 s doubling to 30 s) and the loop is `for attempt in 1..=config.max_attempts` at l.501. No supervisor restarts it |
| No `SessionLease` or `EgressConfig` | Correct: neither exists in any repo. `tantra-core/src/ports.rs` has `Clock`, `SessionStorePort`, `OrderCorrelationPort`, `ExecutionPort` only |
| REST server has no live composition root | Correct: `tantra-runtime-server/src/state.rs:330` uses `ExecGateway::default_sim()`. Runtime gap 0026 (one start-up path) is plan 0027 step 17; runtime 0053 (connect a broker) is step 8 and needs this plan |
| Python adapters lack proxy and shared limits | Done (`tantra-adapters` 0014, 0018, `0aae3ad`) |

Also relevant: the runtime already has PostgreSQL persistence (plan 0027 step 5) and replica-shared operator state (`trading_state_events`). About 13 `reqwest::Client::builder` call sites sit in `tantra-exec`, `tantra-market` and `tantra-agent`. `BrokerExecutor` is at `tantra-exec-core/src/executor.rs:71`.

Design decisions taken here (not operator questions):

- **Fail closed.** A lease that cannot be confirmed means no live order. Never fake a grant.
- **The lease is a port in `tantra-core`; the clock is injected.** `tantra-core` holds only types and the trait. The implementation, its I/O and its renew timer live in `tantra-exec`.
- **The lease is sync**, as the gap asks; implementations that need a database call use a blocking pool and are called from a dedicated renew task, never from an async handler.
- **One owner of the ticker and the token.** Only the lease holder logs in. A process that loses the lease drops its token and its ticker before it does anything else.

## 2. Component Specifications & Phases

Size: **S** one repo and a few files, **M** several files or two repos. Phases follow the layers, L0 first. Each phase ends with its tests (tests only in `tests/`). One commit per repo per phase.

### Phase A — Ports and types (`tantra-core`, L0)

| Step | Repo | Work | Size | Needs |
|---|---|---|---|---|
| A1 | core | Value objects `SessionKey { broker, api_key_id }` (the key id, never the key), `HolderId`, `LeaseGrant { epoch, expires_at }` (`epoch` is a fencing token that grows with each grant) | S | |
| A2 | core | Proposed port `trait SessionLease: Send + Sync { fn acquire(&self, key: &SessionKey, holder: &HolderId, ttl: Duration) -> Result<LeaseGrant, LeaseError>; fn renew(&self, key: &SessionKey, grant: &LeaseGrant) -> Result<LeaseGrant, LeaseError>; fn release(&self, key: &SessionKey, grant: &LeaseGrant) -> Result<(), LeaseError>; }`. `LeaseError`: `HeldByOther { holder, until }`, `Expired`, `Unavailable(PortError)` | S | A1 |
| A3 | core | Proposed `EgressConfig { bind_addr: Option<IpAddr>, proxy_url: Option<SecretString>, no_proxy: Vec<String> }` with `validate()` (proxy URL may carry credentials, so it is a secret and redacted in `Debug`), plus `EgressCheck` trait `fn observed_ip(&self) -> Result<IpAddr, EgressError>` and `EgressError` | S | |
| A4 | core | Tests: `LeaseGrant` ordering and epoch rules, `EgressConfig` parsing and redaction, error mapping to `PortError::unavailable`; a conformance suite `SessionLeaseContract` (generic function over any `SessionLease`) that phases B and C reuse | S | A1–A3 |

### Phase B — Lease, egress and supervision (`tantra-exec`, L2)

| Step | Repo | Work | Size | Needs |
|---|---|---|---|---|
| B1 | exec | `InMemorySessionLease` (single process, injected clock) for tests and paper mode | S | A |
| B2 | exec | `SqliteSessionLease` in the runtime's SQLite file (§3.1; PostgreSQL or a Kubernetes `Lease` only for replicas on several machines): a row per key with holder, epoch and expiry, taken in one `INSERT ... ON CONFLICT DO UPDATE ... WHERE expires_at < now` statement; parameterized SQL; not a session advisory lock, because pool reconnects lose those silently | M | A, §3.1 |
| B3 | exec | `egress` module: one `build_http_client(&EgressConfig, ...)` and one WebSocket connector that apply `bind_addr` (`local_address`) and `proxy_url` and `no_proxy`; replace every `Client::builder` in exec (Zerodha, Upstox, Angel, any other) | M | A3 |
| B4 | exec | `EgressCheck` over a public what-is-my-IP endpoint reached through the same client; start-up check in live mode compares to the registered IP list in config and refuses to start on mismatch or on failure to learn the address (fail closed); paper mode skips it | S | B3 |
| B5 | exec | `SessionGateway`: owns login, token and ticker for one key; starts only after `acquire`; a renew task at ttl/3; on the first failed renew new orders are refused at once and only cancels go out until the grant expires, then token and ticker are dropped (§3.4); release on shutdown. Orders carry the `epoch`; a stale epoch is refused | M | B1, B2, B4 |
| B6 | exec | Supervised ticker: replace the bounded `max_attempts` loop (`ticker.rs:501`) with a supervisor that retries forever with capped backoff and jitter while the lease is held, reports state (`Connected`, `Reconnecting { attempt }`, `Failed`) through a bounded watch channel, re-subscribes after reconnect, and stops on lease loss | M | B5 |
| B7 | exec | `SharedRateLimitStore` implementing `RateLimitStore` on the same database as B2 (one counter row per `RateLimitKey` window, atomic update); thresholds from config only | M | B2 |
| B8 | exec | Tests: two-contender lease test (only one acquires, second gets `HeldByOther`; after expiry the second acquires with a higher epoch) run through `SessionLeaseContract` for B1 and B2 (two processes on one SQLite file); loopback proxy test asserting the proxy sees the configured source address; self-check negative test (mismatched and unreachable address both refuse start); chaos reconnect test (server drops the socket N times, more than the old 8; supervisor still reconnects; stops on lease loss); two-store rate test (two `SharedRateLimitStore` handles never exceed one budget) | M | B1–B7 |

### Phase C — Other HTTP and WebSocket clients (`tantra-market`, `tantra-agent`, L2/L3)

| Step | Repo | Work | Size | Needs |
|---|---|---|---|---|
| C1 | market | Feed clients take `EgressConfig` and build through the exec `egress` helper (or a copy of it if market may not depend on exec; checked 2026-12-23: `tantra-market` has no `tantra-exec` dependency today, so decide the edge first; and if there is no allowed edge move the helper to a small crate in `tantra-core` and note it in A) | S | B3 |
| C2 | agent | LLM and MCP HTTP clients take `EgressConfig` (the LLM call does not need the broker address; default is `no_proxy` for it, set by config) | S | B3 |
| C3 | market, agent | Tests: loopback test per repo asserting the builder applies bind address and proxy; a test that no `Client::builder` remains outside the helper (a source-scan test in `tests/`) | S | C1, C2 |

### Phase D — Composition (`tantra-runtime`, L3)

| Step | Repo | Work | Size | Needs |
|---|---|---|---|---|
| D1 | runtime | Config: `[broker.<name>] session_key`, `[egress]`, `[lease] backend, ttl` read through the single configuration source of plan 0027 step 17 (runtime 0026). Until step 17 lands, read them in the one existing start-up path and note the dependency in the commit | S | B, 0027 step 17 |
| D2 | runtime | Start-up: build `EgressConfig`, run the self-check, acquire the lease, start `SessionGateway`, put it behind `ExecGateway` (replacing `default_sim()` only when a live broker is configured). A replica that does not get the lease serves read-only routes and answers order routes 503 with `session_held_by_other` | M | B5, D1 |
| D3 | runtime | `GET /session` (holder, epoch, ticker state, egress ok) for readiness; `/metrics` counters once step 18 mounts them. Regenerate OpenAPI and clients in the order of plan 0027 rule 7 | S | D2 |
| D4 | runtime | Tests (one binary at a time): second server on the same lease database gets 503 on orders; lease loss mid-run stops order submission; start-up refuses on a bad self-check | M | D2, D3 |

### Phase E — Consumers (`tantra-ui`, L5)

| Step | Repo | Work | Size | Needs |
|---|---|---|---|---|
| E1 | ui | TUI and CLI reqwest clients take `EgressConfig` (they talk to the local runtime, so default `no_proxy` for loopback) and show the session state from `GET /session` | S | D3 |
| E2 | ui | Tests: loopback test for the builder; render test for the session line | S | E1 |

## 3. Decisions only the operator can make

All four answered by the operator on 2026-12-23. Step 7 of plan 0027 is deferred; this plan stays a draft until it is picked up again.

1. **Lease backend: SQLite.** A lease row in the runtime's SQLite database (the same file as approvals and the order ledger), unless a hard requirement for PostgreSQL appears. Limit: SQLite coordinates processes on one host only; replicas on several machines (plan 0022) would need PostgreSQL or a Kubernetes `Lease`, which the `SessionLease` port leaves open.
2. **Every process through the gateway.** The runtime holds the only broker session; research scripts, Python adapters and other tools use its authenticated REST read routes. Separate market-data-only keys are recorded for later in [`docs/future/market-data-only-broker-keys.md`](../future/market-data-only-broker-keys.md) (build when research traffic eats the rate limit).
3. **First broker: Dhan, read-only.** Market data, holdings, positions and order-book reads only; no order placement until the operator says so (no Dhan `BrokerExecutor` write path; order routes stay on the paper gateway). `tantra-market-dhan` already exists for feeds. The egress path (static-IP host or proxy) is still to be chosen before any order placement; reads may run from the current host.
4. **When renew fails: refuse new orders at once, let cancels through until the lease expires.** The first failed renew (`Expired` or `Unavailable`) stops new order submission immediately; cancels of resting orders still go out while the current grant is valid; at `expires_at` the gateway drops its token and ticker (B5). No grace period for new orders.

## 4. Out of scope

- HA topology, deployment modes and rolling-deploy procedure: plan 0022. Release pipeline: plan 0023.
- Daily-loss and order-to-trade limits per replica: runtime 0064 (on hold). B7 shares broker request rates only.
- Order-id map and reconcile after a switch of holder: exec 0005 (closed); a holder change reuses it.
- Connecting a real broker, holdings import and resting orders: plan 0027 step 8 (runtime 0053, 0054, 0055).
- SEBI and broker rules on static IPs: check the current circular and broker notices before the first live day (not decided by code).

## 5. Verification

Per changed Rust repo: `cargo fmt --check`; `cargo clippy --workspace --all-targets --profile prod -- -D warnings`; targeted `cargo test --profile prod --test <name>` (names fixed per phase: `session_lease`, `egress_client`, `egress_selfcheck`, `ticker_supervisor`, `shared_rate_limit` in exec; `egress_builder` in market, agent and ui; `session_gateway_http` in runtime server, run one at a time, never beside another build); `make prod`. Postgres tests use a throwaway container (`scripts/test-postgres.sh` in runtime; the same pattern in exec). Review design-review checklist result (2026-12-23): DAG preserved (ports in L0, impls in L2, composition in L3; C1 checks the market-to-exec edge before use); no concrete broker leaks (the gateway sits behind `BrokerExecutor`); traits first with typed errors; no I/O or clock in `tantra-core`; no floats; unavailability is `PortError::unavailable`; renew and supervisor channels bounded; no sync I/O on Tokio (lease calls only from a dedicated task); state survives restart (lease row, counter rows); secrets use `SecretString` and the proxy URL is redacted; SQL bound by parameter. Open item: the C1 DAG edge.

When all steps are done: delete root gap 0027, index it as closed, and update plan 0027 step 7 and `HANDOFF.md`.
