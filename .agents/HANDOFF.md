# HANDOFF — tantra-labs

**Status**: Root Plan `0025` (**Crate Consolidation & Boundary Rationalization**, Phases `0–6`, `72 → 44` Crates) **COMPLETE (2026-12-01..02; recorded in [`docs/plans/README.md`](../docs/plans/README.md))**; Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–2 COMPLETE** across L0–L3 + **`tantra-ui-web` Derivatives Lab Atomic Design Suite** shipped; **Plan `0024` Phase 3 & Phase 4** next.
Date: 2026-12-03 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Root Gap `0012` Closed: No Fabricated Data Presented as Real (2026-12-03)

- **Runtime** `tantra-runtime` 0027 (`ed447c7`): `GET /api/v2/options/chain` serves `null` (never `0`) for unknown OI / OI change / LTP change / volume / greeks / PCR / max pain / IV percentile / spot change, with per-leg `ltp_source`/`iv_source` and `atm_iv_source`/`spot_source`; no spot + no contracts → 404. OpenAPI dangling `$ref` fix `490565d` (conformance test `every_schema_ref_resolves`); FFI client models regenerated (`d470eab`, `9af9bbb`).
- **Web** `tantra-ui-web` 0079 (`01361fe`): explicit "Option chain unavailable" state (no locally fabricated chain), "—" for nulls, provenance markers, Options Lab OI analytics only from strikes with real OI; dashboard sparkline no longer invented (`3401622`).
- **TUI/CLI** `tantra-ui` 0008 (`7d9fa39`): strategy run/tune/suggest on real runtime daily bars (`--server`, async TUI fetch), real equity curve; synthetic bars only in `tests/`.
- **Adapters** `tantra-adapters` 0013 (`64cf83f`): all 7 brokers raise `MissingBrokerField`/`InstrumentNotFound` instead of zero defaults; cancel re-fetches the order.
- **FFI** `tantra-ffi` 0009 (`3b4511b`, `2d5d9b3`): `RunSummary(processed)`, deadline/signals, required `ts_iso`, no zero-price market fills.
- **Gate**: `make data-gate` (`scripts/check-fabricated-data.sh`, `1743f44`).
- **Verification**: targeted test binaries per repo green (runtime `options_chain*`/`openapi_conformance`/`client_contract`; ui-core/tui/cli strategy tests; ui-web `npm test` 254 + `tsc` + lint; adapters `pytest` 295 + `mypy --strict`; ffi `runner_tests` + `pytest` 549); `make prod` green for runtime, ui, ffi. Not run: full `make test` suites and `next build` (user's `next dev` was running).

## Prior Batches (2026-11-28..2026-12-02, collapsed per `.agents/rules/handoff-hygiene.md`)

- **Plan `0025` Phase 6 + `0019 P2.2` (`50 → 44`, 2026-12-02)**: ADR `0001 §4.2` revised; 5 zero-consumer facades retired (`tantra-market` `be06375`, `tantra-exec` `5f33b5b`, `tantra-runtime` `237f1c2`, `tantra-agent` `e31fea6`); plan 0025 retired into `docs/plans/README.md`.
- **Plan `0025` Phase 5 + `0019 P4.1` (`57 → 50`, 2026-12-02)**: Moved `Decimal` India `segments`/`statutory` cost tables into `tantra-ledger::journal` (fixing L1→L2 DAG inversion) and unified `tantra-ledger` (`1631948`); folded `tantra-exec-slicer` → `tantra-exec-router::slicer` (`95fd78e`); feature-gated `tantra-runtime-api::client` (`1ed3517`); updated consumers (`e6fa36e`, `35a7e89`, `222df6c`, `cb55d99`); retired implemented plans (`data 0009` `c877cef`, `agent 0018/0020` `35a7e89`, `ui 0010` `cb55d99`).
- **Plan `0025` Phases 0–4 (Tier A: `72 → 57`, 2026-12-01..02)**: `tantra-runtime` `dc8aa6e`/`6bbf0a5`, `tantra-market` `115e40e`/`9f8f9b3`, `tantra-agent` `c0f767a`/`f2aae91`/`fc3cbd1`, `tantra-runtime` `9e6cfeb`/`1f4107b`, `tantra-ui` `b26dc04`/`fbe6bd6`, `tantra-ui-web` `30982b9`.
- **Derivatives Lab (`tantra-ui-web`, 2026-11-30) & Plan `0024` Phases 0–2 (2026-11-28..30)**: Atomic `Options Lab` + `Futures Lab`; L0–L3 (`tantra-core` `f09f7ef`, `tantra-data` `e2a8465`/`07d148e`, `tantra-ledger` `fe0d650`, `tantra-risk` `191ee34`, `tantra-market` `eca937b`, `tantra-exec` `5a2f242`, `tantra-agent` `0022`, `tantra-runtime` `0014`).

## Immediate Next Step
0. **Root 0012 follow-ups** (high): `tantra-exec` gap 0015 (Rust broker mappings default missing prices/quantities to `Price::ZERO`; extend `make data-gate` when closed) and `tantra-ui` gap 0014 (`tantra ask` backtest shells out to a Python script on `synthetic_bars`; allow-listed in the gate until closed). Restart the running `tantra serve` (:8000) so the UI sees the new options-chain contract.
1. **Plan `0024` Phase 3**: `tantra-ffi` Plan `0006` (`v12` wheel codegen + portfolio/dossier/cashflow bindings) and `tantra-strategies` Plan `0007` (UC1–UC3 runnable manifests).
2. **Plan `0024` Phase 4 (`tantra-ui-web` Plan `0019` Phases 1, 2 & 3B + `tantra-ui` Plan `0012`)**: Build the UC1–UC3 `ResearchDossier` Atomic Design workbench (`gap 0088`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
