# Rule: Coding Standards, DDD & Hygiene (binding)
Binding for every orchestrator, subagent and PR in all `tantra-labs` repos.

## 1. DDD
1. **Ubiquitous language** from `tantra-core` (`InstrumentId`, `ClientOrderId`, `AlgoId`, `Price`, `Quantity`, `Money`, `Currency`, `OrderSide`, `OrderType`, `TimeInForce`, `Decision`, `TaxLot`, `FillReport`); raw broker symbols never pass the anti-corruption layer.
2. **Rich aggregates** (`OrderStateMachine`, `Portfolio`, `RiskEngine`) own invariants and return `Result<_, DomainError>`; no anemic public-field bags.
3. **Self-validating value objects**: `Price`, `Quantity`, `InstrumentId`, `PriceBand` validate at construction.
4. **AI output is untrusted**: deserialize into closed `tantra_core::Decision` (`#[serde(deny_unknown_fields)]`), enforce `allowed_universe` + SEBI algo ID + price collars, gate everything through `RiskEngine`.

## 2. Language standards
- **Rust**: edition 2024, MSRV 1.85, toolchain 1.97.1; clean under `cargo fmt --check` and `cargo clippy --workspace --all-targets --profile prod -- -D warnings`. No `.unwrap()`/`.expect()` in production request/actor paths (typed errors via `thiserror`); poisoned mutexes recovered only where documented. Never convert monetary `Decimal` to `f64`.
- **Python ≥3.11**: `mypy --strict` (or pyright), `ruff check`/`ruff format --check` clean; `Decimal` built from strings/ints, never floats; delete 0-byte/superseded modules.
- **TypeScript (`tantra-ui-web`)**: `npx tsc --noEmit`, ESLint, `vitest run`, `npm run build` pass; server `ReadableStream` routes implement `cancel()` to abort upstream fetches/close backend WebSockets.

## 3. Naming & hygiene
- Brand is `tantra`/`TANTRA_` (crates, packages, JWT issuers, thread names, env vars). No new `honba`/`HONBA_*`/`vyapaar`/`VYAPAAR_` identifiers, aliases or env vars; when touching legacy ones, migrate/eliminate duplicate paths (e.g. consolidate routers onto `ResilientRouter`).
- Boy-scout: delete unused imports, dead stubs and stale comments in modules you modify.
