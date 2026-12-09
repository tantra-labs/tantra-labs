# HANDOFF — tantra-labs

**Status**: **Agent-A Wave 2 COMPLETE (2026-12-09)** (`tantra-agent bf8cd6d`, `tantra-exec e5cace6`, `tantra-market 16b7029` — all `fmt`, `clippy -D warnings`, `make check`, `make test`, `make prod`, and `wasm32` checks green while Wave 1 runs in parallel); **`GET /api/v2/universes` & `Screener → Save` COMPLETE (2026-12-04)**; Root Plan [`0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–3 and 5 COMPLETE, Phase 4 built (verification pending, root gap `0033`)**.
Date: 2026-12-09 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Agent-A Wave 2 (`tantra-agent`, `tantra-exec`, `tantra-market`, 2026-12-09)

- **`tantra-agent`** (`2773d26`, `b133cbe`, `944cc19`, `477b333`, `bf8cd6d`): Closed gaps `0013`–`0028` and plan `0016`; session-scoped TTL refs, injected clocks, validated codegen escaping, context budget & `Retrying`/`FallbackProvider`, Decimal `evaluate_metrics`, Plan `0013`/`0014`/`0016` tools, `McpAuth`, grounded `TraderLoop`, `DelegateTool` & DAG dependency tests. Trimmed partial/upstream docs for `tantra-runtime` & Plan `0026`.
- **`tantra-exec`** (`73e64a4`, `03d2006`, `2b30b2b`, `1066e57`, `e5cace6`): Closed gaps `0006`, `0008`–`0011`, `0014`, `0016`–`0017`; order normalisation, rate-limit store, durable TWAP slicer, `SharedRiskEngine` freeze limits, `TokenProvider`/Vault/TIF/reconnect token rotation, `audit` v2 hash chain + torn-tail repair + PAN tokenization, SPAN/exposure paper margin model. Gap `0018` kept open; plan `0004` trimmed to Phase C R1–R6.
- **`tantra-market`** (`62519a5`, `45df1d8`, `21083ba`, `16b7029`): Closed gaps `0011`, `0012`, `0020`–`0023` and plan `0003`; tokio-free wasm-clean `CoalescingTickCore`, causal `PatternAnalyzer` (`0002` Phases A–C), `DynIndicator`/`IndicatorSpec`, `Black76Model` & exact CDF, open-time `SessionBarAggregator`, `(Exchange, Symbol)` `InstrumentMaster` keys, `CommodityClass::Agri`, exact-Decimal WS/REST decoding, `QuoteRateLimiter` + `429` retry, `FeedEvent`/`FailoverFeed`/`ReplayFeed`/sharding, `LakehouseFs`/`LocalFs`/`MemoryLakehouseFs` + `ByteLruCache` lazy readers, `LocalRefStore` CAS + `O_EXCL` parts, and intraday option-chain/continuous futures OI readers + `SmartOiZoneDetector`/`FuturesCycleScanner`. Trimmed `0003`, `0013`–`0015`, `0019`, plans `0002`/`0005`/`0006` to remaining `object_store`/`tantra-data` SSOT/L0/daemon items.

## Risk gate (root gap `0013`, ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)) — narrowed, open (2026-12-09)

- **State**: `SharedRiskEngine`, freeze limits, price bands, and `RiskGatedExecutor` active across REST, chat, MCP, and `tantra-exec` (`73e64a4`; `exec` `0008`/`0017` closed).
- **Remaining**: `tantra-ffi` `0003`/`0006`, `tantra-strategies` `0009` + `tantra-runtime` `0055` (real order gateway), `tantra-runtime` `0054` (manual NSE band check), `tantra-risk` Wave 1 items (`0009`, `0011`, `0015`, `0016`).

## Prior Batches (2026-11-28..2026-12-08, collapsed per `.agents/rules/handoff-hygiene.md`)

- **`GET /api/v2/universes` & Screener Save (2026-12-04)** + **Portfolio Lot-SIP Workbench**: `tantra-data` `580cacc`, `tantra-market` `bf0dd14`, `tantra-runtime` `2655189`, `tantra-ui-web` `96ddb1c`, `7f57b25`, `9f1fda4`; client-shim retirement gaps open in `tantra-core` `0014`, `tantra-ledger` `0027`, `tantra-runtime` `0056`, `tantra-strategies` `0021`, `tantra-ui` `0015`, `tantra-ui-web` `0093`.
- **Root gaps `0011` (`credentials`, closed) & `0012` (`no-fabricated-data`)**, **Plan `0025` (`72 → 44` crates, retired)**, **Derivatives Lab + Plan `0024` Phases 0–3, 5** (`tantra-ui-web` `0088` e2e `6d01a8b`; manual root `0033` pending).
- **Plan `0026` (2026-12-08)**: Phase 0.1 (`56b939e`) & Phase 1.1 (`tantra-research` extracted, `tantra-core` `5b298a5`) complete; Wave 1 (`tantra-core`, `tantra-risk`, `tantra-ledger`) in progress in parallel agent.

## Immediate Next Step

0. **Wave 1 -> Wave 3 (`Agent A`)**: Once Wave 1 (`tantra-core`, `tantra-risk`, `tantra-ledger`) finishes, execute Wave 3 (`tantra-runtime` monolith split `runtime-engine`/`runtime-server` + endpoints for `0046`/`0056`/`tantra-agent`/`tantra-exec`), generate canonical `openapi.v2.json`, then run Wave 4 (`tantra-ffi`, `tantra-ui`, downstream Python/`tantra-ui-web`/`tantra-docs` sync).
1. **Plan `0024` Phase 4**: Run root gap `0033` manual verification checklist, close `tantra-ui-web` `0088`, index plans `tantra-ui-web 0019` / `tantra-ui 0012`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; clean up completed `docs/{gaps,plans}/` and update indexes on closure.
