# HANDOFF — tantra-labs

**Status**: backlog checked against the code; one ordered plan for all open work: [`0027`](../docs/plans/0027-backlog-burn-down.md).
Date: 2026-12-23 · Workspace: `tantra-labs`

## Latest batch: private risk-engine state (2026-12-23)

- Plan 0027 step 6 done (`tantra-risk` 0011 closed, `13804f3`): engine fields are private; resume, reduce-only and registry changes exist only as audited `*_by(operator, now)` calls returning a `StateChange`. `PUT /trading-state` answers 409 `limit_halt_in_force` for `active`/`reducing` during a daily-loss or order-to-trade halt unless `override_limit_halt: true` (operator's decision, runtime `32a9ce7`). Python risk methods take `operator` and `ts_iso` (ffi `39f94b5`). Leftovers closed 2026-12-23 (risk 0018).

## Earlier batches (2026-12-22)

- Steps 1–5 of plan 0027: daily-loss limit, synthetic OCO stops, recovered fills, durable order state, PostgreSQL suite. Details and commits: plan 0027 §1.4. Open operator question (§3): keep both SQLite and PostgreSQL?

## Prior batch: backlog audit (2026-12-21)

- Every open gap and plan was compared with the code. 19 gaps and 13 plans were closed, merged or retired; five new gaps filed. `python3 scripts/check_backlog.py` must say OK: it compares the open documents with plan 0027 and with each index.
- **Safety finding** (fixed 2026-12-22): the daily-loss limit could not trip and daily risk counters never reset (`tantra-runtime` 0059, provider `tantra-risk` 0009).
- Plans `0000` and `0021` are replaced by `0027`. Full text of the removed documents: git `197c9d4`.

## Immediate next step

1. Plan 0027 step 6 leftovers (risk 0018) closed 2026-12-23 (risk `2bd195e`, exec `d00c1bb`); runtime 0062 (step 1 leftovers) closed 2026-12-23 (runtime `b3ba905`, `2bc28cb`; risk `9b081b9`; exec `777fd95`); runtime 0063 (step 3 leftovers) closed 2026-12-23 (runtime `067832d`); runtime 0065 (step 4 leftovers) wave 1 done 2026-12-23 (runtime `dfc5291`: 503 frees the key and gives the approval back, unreplicated trading-state change is a 503, concurrency tests); wave 2 (settled positions: runtime `9dabef8`, `0947140`, `aabd97b`) wave 3a (corrupt rows and overflow in settling: runtime `3cce6f7`) and wave 3b (settled-key tombstones, claim re-read: runtime `2d49379`) done too; next is wave 3c (small items and review leftovers), which closes 0065. Step 7 (root 0027, plan [`0028`](../docs/plans/0028-broker-session-gateway-and-static-egress.md)) deferred by the operator; decided: lease in SQLite, first broker Dhan read-only, every process through the gateway (separate data keys: `docs/future/`), and on a failed lease renew new orders stop at once while cancels go out until the lease expires.
2. Then plan 0027 from top to bottom. Its §3 lists what only the operator can do (broker choice, PostgreSQL server, NSE check, manual checks in root gap 0034).

## State worth knowing

- **Live execution** is built and tested, but no broker is connected (`tantra-runtime` 0053). `tantra serve` saves trading halts and refreshes price bands.
- **Risk gate** (ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)): one shared gate on every order path. A crash of the risk or execution actor halts trading; an audited `resume_global_by` resumes it. Engine state is private; every resume names an operator, and limit halts lift only at the IST day change or through `resume_limit_halts_by` (REST: `override_limit_halt`).
- **REST contract**: `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json` is the only source; clients are generated from it.
- **Plan 0026**: `tantra-ffi-py` still links the web server. Its in-process runtime dispatches through the server's router, so removing it needs a design decision, not a dependency swap.
- Per-repo detail: each submodule's `.agents/HANDOFF.md`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; clean up completed `docs/{gaps,plans}/` and update indexes on closure.
