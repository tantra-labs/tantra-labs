# HANDOFF — tantra-labs

**Status**: **Agent-A Wave 3 (`tantra-runtime`) COMPLETE in-repo (2026-12-20)** — gaps closed/trimmed, plan `0026` Ph 4 split done (`tantra-runtime` crates `8 → 4`: `api`, `persistence`, `engine`, `server`); `fmt`, `clippy -D warnings`, `make prod` green; **`openapi.v2.json` canonical at `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json`** (`static_artifact_is_current` green). Waves 1–2 COMPLETE (2026-12-09). Root Plan [`0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) Phases 0–3 and 5 COMPLETE, Phase 4 built (verification pending, root gap `0033`).
Date: 2026-12-21 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — `tantra-ui` Wave 4 + plan 0026 Ph 5/6 (2026-12-20..21)

- **`tantra-ui` compiles again** (imports moved to `tantra-research`), `tantra-ui` `0bdd854..e31dd89`: gaps `0010`, `0013` closed; `0009`, `0011`, `0012`, `0015` narrowed (2026-12-21: wasm `positionSize` `ad8f964`; `tantra ask` over `AcpClient` via ungated `ask_acp.rs` `bce38dd`, `--temperature` no longer applied to `ask`; terminal guard + panic hook + `EventStream` loop, `StrategySource` port + Decimal parsing/Sharpe, TUI dossier Braille payoff + seal table, wasm `xirr`/`twrrSeries`); `0014` still blocked on `tantra-runtime` `0056`. Remaining detail in `tantra-ui/docs/gaps/`.
- **Plan 0026 Ph 5**: `tantra-ui-api-wasm → tantra-ui-wasm` done (refs fixed in `tantra-ui-web` `93adb4b` incl. regenerated bindings, `tantra-ffi`, `tantra-exec`, `tantra-docs`); `tantra-cli`+`tantra-tui → tantra-app` with `tui`/`serve` features done (`54e585d`, `e31dd89`). **Open**: 5.1 `tantra-ffi-py` retarget (still links `tantra-runtime-server`; fitness allowlist `Phase 5`); `tantra-agent` gap `0030` closed (2026-12-21, `2137de5`): `axum` is behind `tantra-agent-mcp/server`, so `tantra-app --no-default-features` is axum-free.
- **Ph 6 (cheap gates only)**: fitness allowlist re-keyed (`api-rest → server/engine`, `d6a765a`; `check_fitness.py` OK but A1/A4 lateral entries remain, so Ph 6.1 "unconditional" is NOT met); fmt+clippy green in 8 Rust workspaces, wasm32 green for L0/L1 crates; architecture docs and plan `0026` retirement NOT done (Ph 5.1, Ph 6.1 outstanding). Manual checks: root gap [`0034`](../docs/gaps/0034-tantra-ui-wave4-manual-verification.md).
- **2026-12-21 closeouts** (all `make prod`/fmt/clippy green): `tantra-ui` `0009` reconnect off the render loop (`6f33af5`; open: Resize handling, manual pty/SIGTERM check); `0012` fan chart (`47a166a`), `ask` on `AcpClient`, wasm `positionSize` (open: wasm `marginRequired` needs a JSON request shape); `0015` lot-SIP wasm bindings (`5276ab1`; open: delete `tantra-ui-web` stand-in, ui-web `0093`); `tantra-ledger` `0027` slice 3 serde (`c1d3b00`); `tantra-agent` `0030` (`2137de5`, runtime `033e7c2`, ui `823eed8`). Other agents' pending work committed on request: `tantra-ffi` `c2d2f99` (research contracts, decimal wire parity, schemas), `tantra-ledger` `efaa87e` (gap `0028`).
- **Plan `0000` Wave 1 leftovers (2026-12-21)**: the three listed cleanups were already landed (ledger `uuid` v4, fitness allowlist, core `0015`). Ledger field locking done: `tantra-ledger` `4fdcc5e` closes `0016` and `0018`(a), runtime readers `d17fd8e`. Still open from that list: core `0017`/`0018` (schema v22, gated on runtime `0056`/`0058` and ffi `0016`), `tantra-risk` `0011` field locking, `tantra-risk` `0015` pinned-host SLA. Runtime `0058`(d) mostly done: fills are journaled, journal and terminal orders archive at day end, performance journals are capped (`tantra-runtime` `7a9cd9d`, `a6949b2`, `a4e6f09`). Remainder in the gap doc.
- **Runtime live execution (2026-12-21)**: runtime `0036` and `0029` closed; `0053` built and tested but **no broker is connected** (`tantra-runtime` `8edbab0..bb5f1d5`, `tantra-exec` `3ad761d` `owns_order`; recovered-fill detail open as `tantra-exec` `0019`). `tantra serve` now saves trading halts and refreshes price bands; before, it did neither. Detail in the runtime handoff.
- **Known quirk**: `cargo test -p tantra-ui-core` alone fails to compile `tests/client_stream_test.rs` (`Uuid::new_v4`, uuid `v4` feature not unified for the single package); workspace runs pass. File a gap if it should be fixed.
- Earlier: Agent-A Wave 3 (`tantra-runtime` split, `openapi.v2.json` canonical, 2026-12-20), Waves 1–2 (2026-12-09); per-repo detail in each submodule's `.agents/HANDOFF.md`.

## Risk gate (root gap `0013`, ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)) — narrowed, open (2026-12-20)

- **State**: `SharedRiskEngine`, freeze limits, price bands, and `RiskGatedExecutor` active across REST, chat, MCP, and `tantra-exec`; supervisor halts trading on risk/execution actor crash and resumes via audited `resume_global_by`.
- **Remaining**: `tantra-ffi` `0003`/`0006`, `tantra-strategies` `0009` + `tantra-runtime` `0055` (gateway impl in strategies; live-broker backing: route to `LiveExecution`, runtime `0053`), `tantra-runtime` `0054` (manual NSE band check), `tantra-risk` consumer migration (`0009`, `0011`, `0015`, `0016`).

## Prior Batches (2026-11-28..2026-12-08, collapsed per `.agents/rules/handoff-hygiene.md`)

- **`GET /api/v2/universes` & Screener Save (2026-12-04)** + **Portfolio Lot-SIP Workbench**: `tantra-data` `580cacc`, `tantra-market` `bf0dd14`, `tantra-runtime` `2655189`, `tantra-ui-web` `96ddb1c`, `7f57b25`, `9f1fda4`; client-shim retirement gaps open in `tantra-core` `0014`, `tantra-ledger` `0027`, `tantra-runtime` `0056`, `tantra-strategies` `0021`, `tantra-ui` `0015`, `tantra-ui-web` `0093`.
- **Root gaps `0011` (`credentials`, closed) & `0012` (`no-fabricated-data`)**, **Plan `0025` (`72 → 44` crates, retired)**, **Derivatives Lab + Plan `0024` Phases 0–3, 5** (`tantra-ui-web` `0088` e2e `6d01a8b`; manual root `0033` pending).

## Immediate Next Step

0. **Continue plan `0000`** (picked up 2026-12-21). Runtime `0058` (d) trade journal, fee entries and (f) exact `Bar` done 2026-12-21 (runtime `1b962f5` needs `tantra-market` `b7ca3fd`: bump both pointers together). Next: f64 quotes and trades (runtime `0024`, provider `tantra-market` first). Runtime `0053` needs the operator to choose a broker and credentials. Independent and smaller: `tantra-risk` `0011` / `0015`. Plan `0000`'s Summary still lists three cleanups that are done.
1. **Plan 0026 Ph 5.1**: retarget `tantra-ffi-py` onto `tantra-runtime-engine` + `-api` (drop `tantra-runtime-server`/axum/tower). NOTE: `tantra-ffi-py`'s `InprocRuntime` dispatches through the `tantra-runtime-server` axum router (`prepare_server`/`AppState`), so the retarget needs a design decision (inproc dispatch via engine+api), not a dependency swap.
2. **Ph 6 closure**: shrink fitness allowlist to zero (agent/runtime composition-root inversion, runtime gap `0026`), update `docs/design/architecture.md`, `0001-crate-topology-audit-and-target.md`, retire plan `0026`.
3. Adopt `tantra-core` v13–v21 contracts in remaining consumers; `tantra-ui` `0012` wasm `marginRequired`; `tantra-ui` `0009` Resize handling; remove the `tantra-ui-web` lot-SIP stand-in (ui-web `0093`) now that the wasm bindings exist.
4. **Plan `0024` Phase 4**: manual verification root gaps `0033`/`0034`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials/tokens/API keys in `tantra_core::SecretString` (expose only at the header/payload/storage boundary); Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; clean up completed `docs/{gaps,plans}/` and update indexes on closure.
