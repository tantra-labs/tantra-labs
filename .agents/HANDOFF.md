# HANDOFF — tantra-labs

**Status**: Root Plan `0025` (**Crate Consolidation & Boundary Rationalization**, Phases `0–6`, `72 → 44` Crates) **COMPLETE (2026-12-01..02; recorded in [`docs/plans/README.md`](../docs/plans/README.md))**; Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–3 and 5 COMPLETE, Phase 4 built (verification pending, root gap `0033`)** + **`tantra-ui-web` Derivatives Lab Atomic Design Suite** shipped; remaining work is the human verification pass.
Date: 2026-12-03 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Risk gate (root gap `0013`, ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)) — narrowed, open (2026-12-03)

- **State**: one `SharedRiskEngine` per process (REST, chat, MCP, exec gate); snapshot persisted and restored restrictively; REST `/trading-state` is the engine kill switch; `RiskGatedExecutor` gates modify / bracket entry / stop widening; price bands (`tantra-data` `reference/price_bands` via `tantra-market`) and freeze limits load into it (FailClosed when bands exist); Python `tantra.risk.RiskEngine` is the native engine; `BaseRestAdapter` refuses live orders unless `allow_live`.
- **Remaining** (see root gap 0013): ffi 0003 (bind other risk types) / 0006 (non-risk parity), strategies 0009 + runtime 0055 (real order gateway), agent 0019 (clock reads), runtime 0054 (manual NSE verification: `tantra-data ingest-price-bands`, then `/health` `risk.price_bands_loaded`), exec 0017 (slicer freeze catalog duplicate), tantra-risk 0008/0009/0011/0015.

## Latest Batch — Root Gap `0011` Closed: Credentials and Tokens No Longer Leak (2026-12-03)

- **Core** `95b1675`: `tantra_core::SecretString` (redacted `Debug`/`Display`, no `Serialize`, zeroize on drop) — the one secret type for exec, market and agent (L0, no lateral edges).
- **Exec** 0007 `92dd2fa` (credentials, session tokens, executor/feed tokens, TOTP key), 0012 `c7879cc`/`abe3b8d` (`TANTRA_{BROKER}_{FIELD}[_FILE]` with deprecated `HONBA_*` alias, `FileCredentialStore`, `SessionStore` + ChaCha20-Poly1305 `EncryptedFileSessionStore` via `SessionManager::with_session_store`). Follow-up gap `exec 0016` (Vault store).
- **Market** 0016 `a35f767`: `SecretString` `TokenProvider`, pooled snapshot client with 10 s timeout, 401/403 → `Auth`, 429 → `MdError::RateLimited`. Follow-up gap `market 0021` (quote rate limit).
- **Agent** 0015 `c643684`/`2074ca0`: redacted provider key, request/response/SSE-line/tool-arg caps, 5xx bodies kept.
- **Adapters** 0015 `9360b1c`/`d7e6a54`: `SecretStr` credentials, scrubbed repr/exceptions, `TANTRA_*` env loading, credential-file permission check.
- **Verification**: per-repo fmt/clippy `-D warnings` + targeted test binaries green (exec-auth all binaries, market core/zerodha/dhan, agent-llm, adapters `pytest` 305 + `mypy --strict`); `make prod` green for core, exec, market, agent; `cargo check --workspace --profile prod` green for runtime, ffi, ui. Not run: full `make test` suites.

## Prior Batches (2026-11-28..2026-12-03, collapsed per `.agents/rules/handoff-hygiene.md`)

- **Root gap `0012` (no fabricated data as real, 2026-12-03)**: runtime `ed447c7`, ui-web `01361fe`, ui `7d9fa39`, adapters `64cf83f`, ffi `3b4511b`/`2d5d9b3`, gate `make data-gate` `1743f44`.
- **Plan `0025` Phase 6 + `0019 P2.2` (`50 → 44`, 2026-12-02)**: ADR `0001 §4.2` revised; 5 zero-consumer facades retired (`tantra-market` `be06375`, `tantra-exec` `5f33b5b`, `tantra-runtime` `237f1c2`, `tantra-agent` `e31fea6`); plan 0025 retired into `docs/plans/README.md`.
- **Plan `0025` Phase 5 + `0019 P4.1` (`57 → 50`, 2026-12-02)**: Moved `Decimal` India `segments`/`statutory` cost tables into `tantra-ledger::journal` (fixing L1→L2 DAG inversion) and unified `tantra-ledger` (`1631948`); folded `tantra-exec-slicer` → `tantra-exec-router::slicer` (`95fd78e`); feature-gated `tantra-runtime-api::client` (`1ed3517`); updated consumers (`e6fa36e`, `35a7e89`, `222df6c`, `cb55d99`); retired implemented plans (`data 0009` `c877cef`, `agent 0018/0020` `35a7e89`, `ui 0010` `cb55d99`).
- **Plan `0025` Phases 0–4 (Tier A: `72 → 57`, 2026-12-01..02)**: `tantra-runtime` `dc8aa6e`/`6bbf0a5`, `tantra-market` `115e40e`/`9f8f9b3`, `tantra-agent` `c0f767a`/`f2aae91`/`fc3cbd1`, `tantra-runtime` `9e6cfeb`/`1f4107b`, `tantra-ui` `b26dc04`/`fbe6bd6`, `tantra-ui-web` `30982b9`.
- **Derivatives Lab (`tantra-ui-web`, 2026-11-30) & Plan `0024` Phases 0–2 (2026-11-28..30)**: Atomic `Options Lab` + `Futures Lab`; L0–L3 (`tantra-core` `f09f7ef`, `tantra-data` `e2a8465`/`07d148e`, `tantra-ledger` `fe0d650`, `tantra-risk` `191ee34`, `tantra-market` `eca937b`, `tantra-exec` `5a2f242`, `tantra-agent` `0022`, `tantra-runtime` `0014`).

## Immediate Next Step
0. **Root 0012 follow-up** (high): `tantra-ui` gap 0014 (narrowed: `tantra ask` portfolio backtests now return an explicit unavailable error; remaining work is wiring `POST /api/v2/backtests` over real lakehouse bars). Restart the running `tantra serve` (:8000) so the UI sees the new options-chain contract.
1. **Plan `0024` Phase 4**: nothing left to build — the UC1–UC3 workbench is implemented (`tantra-ui-web` gap `0088`, e2e `6d01a8b`). Human runs the root gap `0033` manual checklist (runtime tests one binary at a time); then close `0088` and index plans `tantra-ui-web 0019` / `tantra-ui 0012` (their header status lines are stale). Provider-first optional slices: `tantra-runtime` `0051` (re-verify route, enables the disabled drawer button), `0049` (blocked on `tantra-agent` `0027`).
2. **Open observation** (file as a `tantra-agent`/`tantra-runtime` gap if confirmed): dossiers published via the real ACP server carry `session = None` (the headless chat path carries a session); see `tantra-agent-mcp/tests/research_workflow_replay.rs` ACP assertions.

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence (Rust and Python alike).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
