# HANDOFF — tantra-labs

**Status**: Wave 0 gap sweep across Layers 0–6. Closed so far: `tantra-data` `0027`, `tantra-exec` `0004`, `tantra-adapters` `0008`, `tantra-market` `0010`, `tantra-ledger` `0014`, `tantra-core` `0003`/`0005`/`0008`/`0004`, `tantra-runtime` `0020`/`0028`, root `0014` follow-ups, `tantra-risk` `0006`/`0007`, and **`tantra-agent` `0011`/`0012`** (2026-11-28). Next: UI (`ui-web 0079`, `ui 0008`).
Date: 2026-11-28 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — `tantra-agent` Gaps `0011` + `0012` COMPLETE 2026-11-28

- **0011 (MCP stub tools)**: agent `0d60ba8` `RunJobPort` (`tantra-agent-core::run_jobs`) over runtime `/api/v2/backtests` + `/api/v2/sweeps`, plus `get_backtest_run`/`get_sweep_job`; `f3da2db` hash-chained decision audit WAL + recorded `RiskOutcome` (`tantra-agent-replay::decision_audit`, in-memory + SQLite), `TraderLoop::with_decision_audit` fail-closed; `b58797e` `explain_decision` reads the recorded entry (`TANTRA_DECISION_AUDIT_DB`), golden vector; review fixes `2682089`. Unwired tools answer a JSON-RPC error. Follow-ups: agent gaps 0020 (`evaluate_metrics` floats), 0021 (no composition root runs a `TraderLoop` with the audit writer, so production `explain_decision` finds nothing yet).
- **0012 (`propose_trade`)**: agent `51a5431` `ToolRisk::Trade` (always prompts, never session-granted or auto-allowed), `ToolPlan::confirm_each_call` for deletes, ACP drops "Allow always", closed `TradeIntent` without algo id; runtime `42b0d86` + `8b70f81`: sink injects `REST_ALGO_ID`, dry-runs `check_decision` on a cloned `RiskEngine`, fails closed without gate/session, caps pending intents (50 / 5 per session). Known limit: executing an approved intent must re-run the live gate (runtime gap 0007 item 17).

## Prior batches (2026-11-06..2026-11-28, collapsed per `.agents/rules/handoff-hygiene.md`)

- **`tantra-risk` `0006` + `0007` (2026-11-28)**: fail-closed reference data (`RiskLimits::strictness`, `PriceBand::as_of`, core `SCHEMA_VERSION` 11; core `b2cef47`, risk `9bfb3c2`, runtime `e5d67b9` paper/backtest `Permissive`) and `ModifyOrder` through the full gate (risk `3408d9d`). Known: `check_decision` keys every `PlaceOrder` as NSE until `tantra-risk` 0012; runtime gap 0039 (no band/freeze loader).

- **`tantra-core` `0004` (2026-11-27)**: generated `schema::domain_schema()`, frozen snapshots + recursive N-2 `breaking_changes()` gate, `WireEnvelope<T>`, `REST_API_VERSION = "v2"`, `make schema`/`schema-check`/`schema-freeze` (`7926c59`, docs `cf98763`). Follow-up: `tantra-ffi-codegen` own schema + `API_VERSION` (root 0029); `tantra-runtime-api` own `API_VERSION`.
- **`tantra-core` `0008` + root `0014` (2026-11-27)**: currency-safe `Money` (`a1448f5`/`688da93`), callers migrated and checked sums across risk/ledger/exec/agent/runtime/ui. Known: tantra-ui `test_run_ask_backtest_synthesis` needs the `tantra` wheel; `tantra-market-store` → `tantra-agent-analytics` upward edge (root 0015).

- **`tantra-runtime` `0028` (2026-11-26)**: `ZerodhaKiteAdapter::with_executor(Arc<dyn BrokerExecutor>, Handle)`, no owned runtime or credentials, dependency-rule guard (`49647d0`).
- **`tantra-runtime` `0020` + Zed diagnostics (Wave 0 #4, 2026-11-25)**: fail-closed non-loopback bind (`StartupError`, `--allow-insecure-bind`), CORS `AUTHORIZATION` with auth (`769075f`); `tantra-strategies` `3e8482f`, `tantra-ffi` `3a9f45d` typing cleanups.
- **`tantra-ledger` `0014` (Wave 0, 2026-11-25)**: `CORPORATE_ACTION_WIRE_VERSION = 2`, required `instrument`, rupee `Money` dividends, SHA-256 `ActionId` idempotency, `{lot_id}:DM:{action_id}` demerger lots.
- **`tantra-market` `0010` (Wave 0 #3, 2026-11-25)**: Redacted `Debug`/URL/error logging, `WsHandshake` token rotation, dead-connection deadline, integer-ms backoff, and `DhanFeed`/`KiteFeed` resubscribe + snapshot gap-fill (`1a2f55e`/`d13b66d`/`4287579`).
- **`tantra-adapters` `0008` & `tantra-exec` `0004` (Wave 0 #2, 2026-11-25)**: `OrderTag` Base32 wire tags, `BrokerError::OutcomeUnknown`, SOR reconciliation (`d8d7d4a`/`6e24975`/`d2ce1f1`) + Python `idempotency.py`, `AmbiguousOrderError`, 7-broker wire tag parity (`be51d9b`/`6ae89bf`).
- **`tantra-data` `0027` (Wave 0 #1, 2026-11-25)**: `ManifestStore.commit` parent merge, `entries_for_commit`, `tantra-catalog repair --root` (`3b21c30`/`49ff21f`).
- **`tantra-core` `0003` & `0005` (2026-11-24..25)**: Private validated constructors + `PortError::Unavailable`/`AccountId` (`2ff789d`/`d03d8b5`, `ce32fe9`).

## Immediate Next Step
1. **Wave 0 remaining**: UI (`ui-web 0079`, `ui 0008`), CI/lockfiles (root `0024`, `0025`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo test binaries one by one sequentially.
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
