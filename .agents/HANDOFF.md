# HANDOFF — tantra-labs

**Status**: backlog checked against the code; one ordered plan for all open work: [`0027`](../docs/plans/0027-backlog-burn-down.md).
Date: 2026-12-22 · Workspace: `tantra-labs`

## Latest batch: PostgreSQL suite (2026-12-22)

- Plan 0027 step 5 done (`tantra-runtime` 0060 closed): every persistence test runs on PostgreSQL through `scripts/test-postgres.sh` (throwaway podman container, removed after); 25 binaries / 136 tests green on PostgreSQL 17.12. Four kinds of dialect bug fixed, including a shared `CAST AS NUMERIC` that turned SQLite money into floats (reverted to a PostgreSQL-only cast). Open question for the operator (§3): keep both SQLite and PostgreSQL?

## Prior batch: durable order state done (2026-12-22)

- Plan 0027 step 4 done: runtime plan 0018 phases D (retention task, bounded gateway maps, `c92b5a2`) and E (operator state across replicas through `trading_state_events`, `8f3b61e`; review fix `744648b`: remote changes wait while a replica holds its own limit halt). Gap 0021 and plan 0018 closed (`0fe8168`). Leftovers: runtime 0065 (now step 4) and 0064 (limits per replica, §4). PostgreSQL not run: step 5 next, in a throwaway local container (operator's choice).

## Prior batch: durable approvals (2026-12-22)

- Plan 0027 step 4, runtime plan 0018 phase C (`bb093ef`, review fixes `d4e5ac0`): with a database the `approval_queue` table is the only source of truth for approvals; pending items survive a restart and are shared by replicas; only the winner of the atomic decision submits; 503 on store failure; lazy expiry at `max(now - approval_ttl, IST day start)`. Postgres side not run (gap 0060). Next: phase D (retention, bounded gateway maps).

## Prior batch: durable idempotency keys (2026-12-22)

- Plan 0027 step 4, runtime plan 0018 phases A and B (`18a6633`, `4b0dfc2`, `0cbde80`, `813eaef`): with `TANTRA_DATABASE_URL`, each REST idempotency key is claimed in `order_ledger` before the paper venue sees the order and its outcome is saved before the reply; rows are restored at boot; a store failure is a 503 with nothing submitted. Postgres side not run (gap 0060).

## Prior batch: recovered fills from the trade book (2026-12-22)

- Plan 0027 step 3 done (`tantra-exec` 0019 closed, `24d9cc3`, review fixes `a794592`): fills missed by the live stream come from the broker's trade book (`fetch_trades`, Zerodha only) with exact price and time, else a derived fill tagged `ReconciledEstimate`; algo id carried; a priceless fill is no longer counted as seen. Leftovers: `tantra-runtime` 0063 (now step 3).

## Prior batch: synthetic OCO stops (2026-12-22)

- Plan 0027 step 2 done (`tantra-runtime` 0031 closed, `52724ac`): the synthetic-OCO driver re-arms its stop after a partial target fill (cancel, then submit), reports and retries a missing stop, and reconciles with the venue's open orders (provider `tantra-exec` `923eef9`). No production caller yet; no real broker exercised.

## Prior batch: daily-loss limit (2026-12-22)

- Plan 0027 step 1 done (`tantra-runtime` plan 0017, gap 0059 closed): the gate starts each IST day itself (`tantra-risk` `eddfc31`); live fills report realized losses to it and a restart rebuilds today's losses from the fill logs; after the limit trips, orders that only close held positions still pass (REST, live risk actor and account router, `tantra-exec` `RiskGatedExecutor`), checked against the broker in live trading. Operator and order-to-trade halts still block everything but cancels.
- Leftovers: `tantra-runtime` 0062 (now step 1 of plan 0027).

## Prior batch: backlog audit (2026-12-21)

- Every open gap and plan was compared with the code. 19 gaps and 13 plans were closed, merged or retired; five new gaps filed. `python3 scripts/check_backlog.py` must say OK: it compares the open documents with plan 0027 and with each index.
- **Safety finding** (fixed 2026-12-22): the daily-loss limit could not trip and daily risk counters never reset (`tantra-runtime` 0059, provider `tantra-risk` 0009).
- Plans `0000` and `0021` are replaced by `0027`. Full text of the removed documents: git `197c9d4`.

## Immediate next step

1. Plan 0027 step 6: `tantra-risk` 0011 (private engine fields, only audited resume calls; migrate runtime, agent, ffi first). Steps 1, 3 and 4 hold leftovers (runtime 0062, 0063, 0065).
2. Then plan 0027 from top to bottom. Its §3 lists what only the operator can do (broker choice, PostgreSQL server, NSE check, manual checks in root gap 0034).

## State worth knowing

- **Live execution** is built and tested, but no broker is connected (`tantra-runtime` 0053). `tantra serve` saves trading halts and refreshes price bands.
- **Risk gate** (ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)): one shared gate on every order path. A crash of the risk or execution actor halts trading; an audited `resume_global_by` resumes it.
- **REST contract**: `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json` is the only source; clients are generated from it.
- **Plan 0026**: `tantra-ffi-py` still links the web server. Its in-process runtime dispatches through the server's router, so removing it needs a design decision, not a dependency swap.
- Per-repo detail: each submodule's `.agents/HANDOFF.md`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; clean up completed `docs/{gaps,plans}/` and update indexes on closure.
