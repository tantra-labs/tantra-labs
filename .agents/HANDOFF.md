# HANDOFF — tantra-labs

**Status**: **Agent-A Wave 1 + Plan `0026` Ph 0–1 COMPLETE (2026-12-09)** & **Wave 2 COMPLETE** (`tantra-agent bf8cd6d`, `tantra-exec e5cace6`, `tantra-market 16b7029`; all `fmt`, `clippy -D warnings`, `test`, `make prod`, `wasm32`, and `check_fitness.py` green); **`GET /api/v2/universes` & `Screener → Save` COMPLETE (2026-12-04)**; Root Plan [`0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–3 and 5 COMPLETE, Phase 4 built (verification pending, root gap `0033`)**.
Date: 2026-12-09 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batches

- **Wave 1 + Plan `0026` Ph 0–1 (2026-12-09)**:
  - **`tantra-core`**: Closed `0015` (`LotClassification` now wired in `tantra-ledger` `383f2e1`) & `0016` (`4bd751e`); `SCHEMA_VERSION = 21` (`make schema-check` + `wasm32` green); breaking `v22` (`0017`/`0018`) deferred for Wave 3/4 consumer alignment (see [`tantra-core/.agents/HANDOFF.md`](../tantra-core/.agents/HANDOFF.md)).
  - **`tantra-risk`**: `taskset -c 0` pinned `latency_tail` recorded in `0015` (`p99 = 7.613 µs`, `p99.99 = 31.918 µs > 15 µs` on unisolated desktop); field privatization (`0011`) & `0009` signature migration deferred to Wave 3/4 (see [`tantra-risk/.agents/HANDOFF.md`](../tantra-risk/.agents/HANDOFF.md)).
  - **`tantra-ledger`**: Dropped `uuid` `"v4"` for clean `wasm32-unknown-unknown`, updated `0015` close SHA (`6083a3b`), full `prod` + `wasm32` green (see [`tantra-ledger/.agents/HANDOFF.md`](../tantra-ledger/.agents/HANDOFF.md)).
  - **Plan `0026` Ph 0.4 + Fitness**: Removed `axum` from `tantra-exec-zerodha` `[dependencies]` (bounded Tokio HTTP/1.1 `PostbackListener`); pruned stale `scripts/fitness/allowlist.toml` entries (`check_fitness.py` `A1–A6: 0 violations, packages=44 -> OK`, `19` pytest green).
- **Agent-A Wave 2 (`tantra-agent bf8cd6d`, `tantra-exec e5cace6`, `tantra-market 16b7029`, 2026-12-09)** — collapsed per `.agents/rules/handoff-hygiene.md`; all Wave 2 L2/L3A crates & `wasm32` checks green.

## Risk gate (root gap `0013`, ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)) — narrowed, open (2026-12-09)

- **State**: `SharedRiskEngine`, freeze limits, price bands, and `RiskGatedExecutor` active across REST, chat, MCP, and `tantra-exec` (`73e64a4`; `exec` `0008`/`0017` closed).
- **Remaining**: `tantra-ffi` `0003`/`0006`, `tantra-strategies` `0009` + `tantra-runtime` `0055` (real order gateway), `tantra-runtime` `0054` (manual NSE band check), `tantra-risk` consumer migration (`0009`, `0011`, `0015`, `0016`).

## Prior Batches (2026-11-28..2026-12-08, collapsed per `.agents/rules/handoff-hygiene.md`)

- **`GET /api/v2/universes` & Screener Save (2026-12-04)** + **Portfolio Lot-SIP Workbench**: `tantra-data` `580cacc`, `tantra-market` `bf0dd14`, `tantra-runtime` `2655189`, `tantra-ui-web` `96ddb1c`, `7f57b25`, `9f1fda4`; client-shim retirement gaps open in `tantra-core` `0014`, `tantra-ledger` `0027`, `tantra-runtime` `0056`, `tantra-strategies` `0021`, `tantra-ui` `0015`, `tantra-ui-web` `0093`.
- **Root gaps `0011` (`credentials`, closed) & `0012` (`no-fabricated-data`)**, **Plan `0025` (`72 → 44` crates, retired)**, **Derivatives Lab + Plan `0024` Phases 0–3, 5** (`tantra-ui-web` `0088` e2e `6d01a8b`; manual root `0033` pending).

## Immediate Next Step

0. **Adopt `tantra-core` provider-done contracts (`v13`–`v21`, gaps `0006`–`0014`) across downstream consumers (`tantra-agent`, `tantra-runtime`, `tantra-risk`, `tantra-adapters`, `tantra-strategies`, `tantra-ffi`, `tantra-ui`, `tantra-ui-web`)**, then execute **Wave 3 (`tantra-runtime` monolith split + canonical `openapi.v2.json`)** and **Wave 4 (`tantra-ffi`, `tantra-ui`, `v22` breaking cleanup)**.
1. **Plan `0024` Phase 4**: Run root gap `0033` manual verification checklist, close `tantra-ui-web` `0088`, index plans `tantra-ui-web 0019` / `tantra-ui 0012`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; clean up completed `docs/{gaps,plans}/` and update indexes on closure.
