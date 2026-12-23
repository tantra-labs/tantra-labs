# Market-data-only broker keys for research processes

**Recorded**: 2026-12-23 · **Decided by**: operator · **Related**: plan [`0028`](../plans/0028-broker-session-gateway-and-static-egress.md) §3 item 2, root gap [`0027`](../gaps/0027-live-broker-session-gateway-and-static-egress.md)

## Decision today

Every process goes through the gateway: the runtime holds the only broker session (Dhan, read-only), and research scripts, Python adapters and other tools read market data, holdings and positions through its authenticated REST read routes. Reasons: one machine, read-only, SQLite; the runtime already has authenticated REST and a rate-limit store (`RateLimitStore` in `tantra-exec-core`), so the gateway mostly means opening read routes.

## The idea for later

Give research processes their own market-data-only broker key, so they talk to the broker directly instead of through the gateway.

## Build it when

- Research traffic starts eating the gateway's broker rate limit (reads for the trading path wait or get throttled), or
- research has to run while the runtime is stopped.

## What it would need

- A second key per broker, with its own credentials (`TANTRA_{BROKER}_{FIELD}`, `SecretString`) and, if the broker requires it, its own data subscription and registered IP. Check the broker's current terms first.
- Session and token handling for that key in the Python adapters (`tantra_adapters`, which already have `RateLimiterRegistry` and `proxy_url`/`source_address`) and, if Rust tools use it, in `tantra-market`.
- A rule that the trading key never leaves the gateway, and that data-only keys can never place orders (separate config name, refused by the executor).
- Monitoring for two sessions instead of one; a note that data from the two paths can differ slightly in time.

## Until then

If the rate limit gets tight before this is built, give order and trading-path reads priority over research reads in the gateway's rate-limit classes.
