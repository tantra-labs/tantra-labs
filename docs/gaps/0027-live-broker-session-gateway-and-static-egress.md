# 0027 — Live-broker session gateway (singleton per API key) and static egress IP

**Status**: open (`tantra-adapters` `0014` & `0018` closed; Rust `SessionLease`, `EgressConfig`, supervised ticker, composition root & shared rate limits remain)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: deployment · **Severity**: high
**Plan**: [0028](../plans/0028-broker-session-gateway-and-static-egress.md), [0022](../plans/0022-future-deployment-architecture.md)

## What's stubbed or hardcoded

Brokers (Kite, Upstox, Angel) invalidate the prior token on login and require a registered static IP per API key.
Today nothing owns the live session and no Rust outbound client can pin its source address.

- No singleton broker-session gateway or lease across processes: login in a second runtime replica, a Python
  adapter script or a rolling deploy evicts the live session; tokens are in memory.
- The WS ticker gives up after 8 attempts with no supervisor (`tantra-exec-zerodha` `ticker.rs:440-456` config, loop at `:501`).
- The REST server only has `ExecGateway::default_sim()`; there is no live composition root.
- Static egress: HTTP/WS clients in exec, market feeds, TUI/CLI reqwest clients and the agent LLM client have no
  bind-address or proxy option (`tantra-adapters` now supports `proxy_url`/`source_address` + locked `build_refresh()`).
- Rate limiters are process-local: the `RateLimitStore` port exists in `tantra-exec-core` (`ratelimit.rs`) but only `InMemoryRateLimitStore` implements it; a shared store is missing, and so is one for the risk order-rate limiter. Two processes sharing a key double the rate.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| [exec plan 0004 R4](../../tantra-exec/docs/plans/0004-design-review-2026-11.md) | high | Session lease, supervised ticker, egress config |
| [runtime 0026](../../tantra-runtime/docs/gaps/0026-single-composition-root-serve.md) | high | One composition root wiring real brokers |
| [exec 0005](../../tantra-exec/docs/gaps/README.md#closed-gaps) | high | In-memory order-id map, no reconcile |
| [risk 0010](../../tantra-risk/docs/gaps/README.md#closed-gaps) | high | Per-process risk state, unshared kill switch |
| ~~[tantra-adapters 0014, 0018](../../tantra-adapters/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06, `0aae3ad`)* | ~~n/a~~ | Added `proxy_url`/`source_address`, per-key `RateLimiterRegistry`, and thread-safe `build_refresh()` lock |

## Why

- A rolling update or a research script using the live key logs the trading session out mid-order; in-flight
  orders lose status and idempotency (see 0010 (closed)).
- Cloud and Kubernetes pod egress changes with the node; orders from an unregistered IP are rejected or, worse,
  accepted from an unexpected source. Verify the current SEBI circular and broker notices for the exact rules.

## How to close it

1. `tantra-core` (owner of ports): add a synchronous `SessionLease` port (acquire, renew, release) and shared
   `EgressConfig { bind_addr, proxy_url, no_proxy }` types.
2. `tantra-exec`: implement the lease (Postgres advisory lock or Kubernetes Lease); run the gateway as a singleton
   (`Recreate` strategy); supervise the ticker; apply `EgressConfig` in every HTTP/WS builder; startup egress-IP
   self-check that fails closed in live mode.
3. `tantra-runtime`: single composition root (runtime 0026) wiring the real gateway; other processes call the
   gateway API or use market-data-only keys.
4. `tantra-market`, `tantra-agent`, `tantra-ui`: consume `EgressConfig`. (~~`tantra-adapters` `proxy_url`/`source_address` & locked refresh~~ — **Done 2026-12-06 (`0aae3ad`)**.)
5. Add a shared `RateLimitStore` implementation (the port exists) behind the gateway or a leased shared counter so thresholds are config, never inferred.

**Verification**: two-contender lease test; chaos reconnect test; loopback-proxy integration test asserting the
source address; startup self-check negative test.

## Related

- [0013](README.md#closed-gaps), [0023](0023-tamper-evident-audit-trail-unification.md);
  plan 0022 covers the HA and deployment topology.
