# HANDOFF — tantra-labs

**Status**: **`GET /api/v2/universes` Lakehouse Projection + `Screener → Save as Watchlist / Portfolio` COMPLETE (2026-12-04)** (`tantra-data 580cacc`, `tantra-market bf0dd14`, `tantra-runtime 2655189`, `tantra-ui-web 96ddb1c`); **`tantra-ui-web` Portfolio Rebalance & Dynamic Lot-SIP Backtest Workbench** **COMPLETE (2026-12-04)**; Root Plan `0025` (**Crate Consolidation**, `72 → 44` Crates) **COMPLETE**; Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–3 and 5 COMPLETE, Phase 4 built (verification pending, root gap `0033`)** + **`tantra-ui-web` Derivatives Lab Atomic Design Suite** shipped.
Date: 2026-12-04 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Risk gate (root gap `0013`, ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)) — narrowed, open (2026-12-03)

- **State**: one `SharedRiskEngine` per process (REST, chat, MCP, exec gate); snapshot persisted and restored restrictively; REST `/trading-state` is the engine kill switch; `RiskGatedExecutor` gates modify / bracket entry / stop widening; price bands (`tantra-data` `reference/price_bands` via `tantra-market`) and freeze limits load into it (FailClosed when bands exist); Python `tantra.risk.RiskEngine` is the native engine; `BaseRestAdapter` refuses live orders unless `allow_live`.
- **Remaining** (see root gap 0013): ffi 0003 (bind other risk types) / 0006 (non-risk parity), strategies 0009 + runtime 0055 (real order gateway), agent 0019 (clock reads), runtime 0054 (manual NSE verification: `tantra-data ingest-price-bands`, then `/health` `risk.price_bands_loaded`), exec 0017 (slicer freeze catalog duplicate), tantra-risk 0008/0009/0011/0015.

## Latest Batch — `GET /api/v2/universes` Lakehouse Projection & Screener Save as Watchlist / Portfolio (2026-12-04)

- **`tantra-data` (`580cacc`)**: Added canonical `reference/index_membership` Parquet projection (`tantra_data/domain/index_membership_projection.py`, NSE constituent CSV parser in `nse_classification.py`, CLI `ingest-index-membership` / `ingest-all-reference` flags), updated `docs/design/lakehouse-v3-snapshot-contract.md`, verified (`pytest` 8/8, `ruff`, `mypy`), and seeded local dev lakehouse (`nifty50`: 50 rows, `nifty200_alpha30`: 30 rows).
- **`tantra-market` (`bf0dd14`)**: Added `IndexMembershipProjectionReader` in `crates/tantra-market-store/src/import/index_membership_projection.rs` with point-in-time (`as_of`), exchange, and substring filtering (`index_membership_contract` 4/4, `reference_projections_contract` 8/8, `make prod`).
- **`tantra-runtime` (`2655189`)**: Added `tantra-runtime-api::universes` DTOs, `GET /api/v2/universes` and `GET /api/v2/universes/{id}` handlers in `tantra-runtime-api-rest/src/universes.rs` (`READ` scope), OpenAPI 3.1 paths/schemas (`schema/openapi.v2.json`), and contract tests (`openapi_conformance` 8/8, `route_registry` 6/6, `universes` 4/4).
- **`tantra-ui-web` (`96ddb1c`)**:
  - **Dynamic Universes**: Regenerated `src/lib/api-schema.d.ts`, wired `listUniverses` / `getUniverse` in `tantra-runtime-client.ts`, and updated `PortfolioScreen.tsx` & `PortfolioStrategyTab.tsx` to load lakehouse universes dynamically (static presets retained strictly as offline fallback).
  - **Screener → Save as Watchlist / Portfolio**: Added `src/lib/screener-save.ts`, multi-row checkbox selection in `ScreenerTable.tsx`, bulk watchlist create/merge in `watchlists-store.ts`, `createPortfolio` return handle in `portfolios-store.ts`, and the **"Save [selection] as Watchlist / Portfolio"** flow in `ScreenerTabContent.tsx` (`check:api-contract`, `tsc --noEmit`, `lint`, `npm test` 278/278).
- **Portfolio Workbench & Remaining Upstream Gaps**:
  - Client `equal_weight_lot_sip`, WASM `orderFees` (`tantra-ui d5eaa52`), and seeded portfolio UI shipped in `tantra-ui-web` `7f57b25`, `9f1fda4`.
  - Remaining upstream gaps to retire client shims: `tantra-core` `2e895aa` ([`0014`](../tantra-core/docs/gaps/0014-dynamic-lot-cashflow-schedule-and-cadences.md)), `tantra-ledger` `c5c2409` ([`0027`](../tantra-ledger/docs/gaps/0027-full-pool-rebalance-and-unaffordable-pruning.md)), `tantra-runtime` `532bf25` ([`0056`](../tantra-runtime/docs/gaps/0056-parameterized-portfolio-backtest-and-rebalance-api.md) — `GET /api/v2/universes` now done; parameterized `POST /api/v2/backtests`, `POST /api/v2/portfolios/{id}/rebalance`, and `MAX_BASKET_ORDERS = 20` remain), `tantra-strategies` `fef5288` ([`0021`](../tantra-strategies/docs/gaps/0021-equal-weight-lot-sip-parity-and-catalog-manifest.md)), `tantra-ui` `d5eaa52` ([`0015`](../tantra-ui/docs/gaps/0015-wasm-xirr-twrr-and-lot-sip-bindings.md)), `tantra-ui-web` `9f1fda4` ([`0093`](../tantra-ui-web/docs/gaps/0093-client-portfolio-lot-sip-backtest-and-strategy-catalog.md)).

## Prior Batches (2026-11-28..2026-12-03, collapsed per `.agents/rules/handoff-hygiene.md`)

- **Root gap `0011` closed (credentials & tokens, 2026-12-03)**: `tantra-core` `95b1675` (`SecretString`), `tantra-exec` `92dd2fa`/`c7879cc`/`abe3b8d` (`EncryptedFileSessionStore`), `tantra-market` `a35f767`, `tantra-agent` `c643684`/`2074ca0`, `tantra-adapters` `9360b1c`/`d7e6a54` (`SecretStr`, `TANTRA_*`).
- **Root gap `0012` (no fabricated data as real, 2026-12-03)**: runtime `ed447c7`, ui-web `01361fe`, ui `7d9fa39`, adapters `64cf83f`, ffi `3b4511b`/`2d5d9b3`, gate `make data-gate` `1743f44`.
- **Plan `0025` Phases 0–6 + `0019` (`72 → 44`, 2026-12-01..02)**: ADR `0001 §4.2` revised; `tantra-ledger` unified with India statutory costs (`1631948`); 6 umbrella facades retired (`e31fea6`, `be06375`, `5f33b5b`, `237f1c2`, `e9354f8`, `1c9aeed`); Plan `0025` retired.
- **Derivatives Lab (`tantra-ui-web`, 2026-11-30) & Plan `0024` Phases 0–2 (2026-11-28..30)**: Atomic `Options Lab` + `Futures Lab`; L0–L3 (`tantra-core` `f09f7ef`, `tantra-data` `e2a8465`/`07d148e`, `tantra-ledger` `fe0d650`, `tantra-risk` `191ee34`, `tantra-market` `eca937b`, `tantra-exec` `5a2f242`, `tantra-agent` `0022`, `tantra-runtime` `0014`).

## Immediate Next Step
0. **Root 0012 & Portfolio Strategy follow-up** (high): `tantra-ui` gap 0014 (`tantra-runtime` `36f1d09` added `backtest_submit`/`backtest_get` clients; wire `POST /api/v2/backtests` over real lakehouse bars) and remaining items of `tantra-runtime` gap `0056` / `tantra-ui-web` gap `0093` (migrate client-side portfolio lot-SIP runner once parameterized portfolio backtest/rebalance endpoints land). Rebuild & restart running `tantra serve` (`:8000`) so UI hits live `GET /api/v2/universes`.
1. **Plan `0024` Phase 4**: UC1–UC3 workbench implemented (`tantra-ui-web` gap `0088`, e2e `6d01a8b`); human runs the root gap `0033` manual checklist (runtime tests one binary at a time), then close `0088` and index plans `tantra-ui-web 0019` / `tantra-ui 0012`. Optional slices: `tantra-runtime` `0051`, `0049` (blocked on `tantra-agent` `0027`).
2. **Open observation** (file as `tantra-agent`/`tantra-runtime` gap if confirmed): dossiers published via the real ACP server carry `session = None` (headless chat path carries a session); see `tantra-agent-mcp/tests/research_workflow_replay.rs` ACP assertions.

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence (Rust and Python alike).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
