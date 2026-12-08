---
paths: ["**/*.rs","**/Cargo.toml","**/Makefile"]
---
# Coding, DDD & Hygiene (binding)
## DDD
1. Ubiquitous language from `tantra-core` (InstrumentId, ClientOrderId, AlgoId, Price, Quantity, Money, Currency, OrderSide, OrderType, TimeInForce, Decision, TaxLot, FillReport); raw broker symbols never pass the anti-corruption layer.
2. Rich aggregates (OrderStateMachine, Portfolio, RiskEngine) own invariants and return `Result<_, DomainError>`; no anemic public-field bags.
3. Value objects (Price, Quantity, InstrumentId, PriceBand) self-validate at construction.
4. AI output is untrusted: deserialize into closed `tantra_core::Decision` (`#[serde(deny_unknown_fields)]`), enforce `allowed_universe` + SEBI algo ID + price collars, gate through `RiskEngine`.
## Standards
- Rust: edition 2024, MSRV 1.85, toolchain 1.97.1; clean under `cargo fmt --check` and `cargo clippy --workspace --all-targets --profile prod -- -D warnings`. No `.unwrap()`/`.expect()` in production request/actor paths (typed `thiserror` errors); recover poisoned mutexes only where documented. Never convert monetary `Decimal` to `f64`.
- Python >=3.11: `mypy --strict`, `ruff check`/`ruff format --check` clean; `Decimal` from strings/ints, never floats; delete 0-byte/superseded modules.
- TypeScript (`tantra-ui-web`): `npx tsc --noEmit`, ESLint, `vitest run`, `npm run build` pass; server `ReadableStream` routes implement `cancel()` to abort upstream fetches/close backend WebSockets.
## Naming & hygiene
- Brand is `tantra`/`TANTRA_` everywhere (crates, packages, JWT issuers, threads, env vars). No new `honba`/`HONBA_*`/`vyapaar`/`VYAPAAR_` identifiers/aliases/env vars; when touching legacy ones, migrate and remove duplicate paths (consolidate routers onto `ResilientRouter`).
- Boy-scout: delete unused imports, dead stubs, stale comments in modules you modify.
