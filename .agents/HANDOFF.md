# HANDOFF — tantra-labs

**Status**: **Agent-A Wave 3 (`tantra-runtime`) COMPLETE in-repo (2026-12-20)** — gaps closed/trimmed, plan `0026` Ph 4 split done (`tantra-runtime` crates `8 → 4`: `api`, `persistence`, `engine`, `server`); `fmt`, `clippy -D warnings`, `make prod` green; **`openapi.v2.json` canonical at `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json`** (`static_artifact_is_current` green). Waves 1–2 COMPLETE (2026-12-09). Root Plan [`0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) Phases 0–3 and 5 COMPLETE, Phase 4 built (verification pending, root gap `0033`).
Date: 2026-12-20 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Agent-A Wave 3 (`tantra-runtime`, 2026-12-20)

- **Closed**: `0034`, `0035`, `0057`, `0018`, `0032`, `0037`. **Trimmed (partial)**: `0019`, `0021`–`0025`, `0029`, `0031`, `0033`, `0036`, `0038`, `0043`, `0044`, `0046`, `0047`, `0049`, `0055`, `0056`, `0058`; `0026`, `0053`, `0054` open (composition root, live execution bootstrap, manual NSE check). Details live in [`tantra-runtime/docs/gaps/README.md`](../tantra-runtime/docs/gaps/README.md).
- **Split** (`c25077a` S1 engine merge, `895edf2..2635011` S2 logic extraction, `9ea5999` S3 rename): `tantra-runtime-engine` owns `actors/strategy/backtest/jobs/testing` + `runtime/portfolio/chat/exec/research`; `tantra-runtime-server` (ex `api-rest`) is still ~24.7k LOC, not the ~8k target — `AppState` couples handlers to logic (follow-up: `AppState`-free engine context struct). Engine is axum-free (guard test `engine_dependency_rules`).
- **Consumers repointed**: `tantra-agent 69c8692`, `tantra-ffi e93e4fd` (5 one-line renames only; `cargo check -p tantra-ffi-py --profile prod` green; its other uncommitted edits are NOT mine and remain uncommitted), `tantra-ui defcc35` (**`tantra-ui` still fails to compile** on unrelated missing `tantra_core::{screener, ResearchDossier, UseCaseKind, PayoffCurveSpec}`, so that repoint is unverified by a build).
- **Not run (user decision: server tests too slow, interfere with dev)**: ~90 `tantra-runtime-server` test binaries except `route_registry`/`openapi_conformance` and those passed in-batch. Run them on a quiet machine before sign-off.
- **Breaking**: SQLite migrations renumbered; existing SQLite dev DBs now fail closed with a migration-drift error (recreate). `CronSchedule::next_execution` defaults to IST.
- Earlier waves collapsed: Wave 1 + Plan `0026` Ph 0–1 (`tantra-core` v21, `tantra-risk` `0015`, `tantra-ledger` `6083a3b`); Wave 2 (`tantra-agent bf8cd6d`, `tantra-exec e5cace6`, `tantra-market 16b7029`). Per-repo detail in each submodule's `.agents/HANDOFF.md`.

## Risk gate (root gap `0013`, ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)) — narrowed, open (2026-12-20)

- **State**: `SharedRiskEngine`, freeze limits, price bands, and `RiskGatedExecutor` active across REST, chat, MCP, and `tantra-exec`; supervisor halts trading on risk/execution actor crash and resumes via audited `resume_global_by`.
- **Remaining**: `tantra-ffi` `0003`/`0006`, `tantra-strategies` `0009` + `tantra-runtime` `0055` (gateway impl in strategies; live-broker backing needs `0053`), `tantra-runtime` `0054` (manual NSE band check), `tantra-risk` consumer migration (`0009`, `0011`, `0015`, `0016`).

## Prior Batches (2026-11-28..2026-12-08, collapsed per `.agents/rules/handoff-hygiene.md`)

- **`GET /api/v2/universes` & Screener Save (2026-12-04)** + **Portfolio Lot-SIP Workbench**: `tantra-data` `580cacc`, `tantra-market` `bf0dd14`, `tantra-runtime` `2655189`, `tantra-ui-web` `96ddb1c`, `7f57b25`, `9f1fda4`; client-shim retirement gaps open in `tantra-core` `0014`, `tantra-ledger` `0027`, `tantra-runtime` `0056`, `tantra-strategies` `0021`, `tantra-ui` `0015`, `tantra-ui-web` `0093`.
- **Root gaps `0011` (`credentials`, closed) & `0012` (`no-fabricated-data`)**, **Plan `0025` (`72 → 44` crates, retired)**, **Derivatives Lab + Plan `0024` Phases 0–3, 5** (`tantra-ui-web` `0088` e2e `6d01a8b`; manual root `0033` pending).

## Immediate Next Step

**Next: `tantra-ui` (L5)** — make `tantra-ui-core`/`tantra-cli` compile against current `tantra-core` (`screener`, `ResearchDossier`, `UseCaseKind`, `PayoffCurveSpec` moved to `tantra-research`/`tantra-core` per plan `0026`), verify the `tantra-runtime-server` repoint (`defcc35`), then Wave 4 `tantra-ui` gaps `0009`–`0015` and plan `0026` Ph 5 (rename `tantra-ui-api-wasm` → `tantra-ui-wasm`, merge `tantra-cli`+`tantra-tui` → `tantra-app`).

0. **Then**: adopt `tantra-core` provider-done contracts (`v13`–`v21`, gaps `0006`–`0014`) across remaining consumers (`tantra-risk`, `tantra-adapters`, `tantra-strategies`, `tantra-ui-web`), and Wave 4 (`tantra-ffi` gaps `0003`–`0008`, `0010`–`0011`, `0015`; `v22` breaking cleanup; regenerate TS/Python/docs stubs from the canonical `openapi.v2.json`).
1. **Plan `0024` Phase 4**: Run root gap `0033` manual verification checklist, close `tantra-ui-web` `0088`, index plans `tantra-ui-web 0019` / `tantra-ui 0012`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; clean up completed `docs/{gaps,plans}/` and update indexes on closure.
