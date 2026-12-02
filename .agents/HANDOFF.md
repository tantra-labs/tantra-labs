# HANDOFF — tantra-labs

**Status**: Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–2 COMPLETE** across L0–L3 (`tantra-core` `0007`, `tantra-data` `0012`, `tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`+`0018`, `tantra-exec` `0005`, `tantra-agent` `0022`, `tantra-runtime` `0014`), **`tantra-ui-web` Derivatives Lab Atomic Design Suite (`Options Lab` & `Futures Lab`)** **SHIPPED & VERIFIED**, and Root Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) (**Crate Consolidation & Boundary Rationalization**) **Phases 0–5 COMPLETE (`72 → 50` Crates, 2026-12-01..02)**; Phase 6 (Retire 6 Zero-Consumer Umbrella Facades: `50 → 44`) Ready.
Date: 2026-12-02 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Plan `0025` Phase 5 + `0019 P4.1` Complete & Completed Plan Docs Cleaned (`57 → 50` Crates, 2026-12-02)

- **Executed Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) Phase 5 (`P5.1`–`P5.3`) + Plan `0019 P4.1`**:
  - **`P5.1` & `0019 P4.1` (`tantra-ledger` `1631948`, `tantra-market` `e6fa36e`, `tantra-agent` `35a7e89`, `tantra-ffi` `222df6c`)**: Relocated `Decimal` India `segments` & `statutory` cost tables from `tantra-market-finance` into `tantra-ledger::journal` (fixing the L1 → L2 DAG inversion), unified all 6 L1 ledger crates into single crate `tantra-ledger` (`crates/tantra-ledger/{tests,benches}`), and migrated all downstream workspaces.
  - **`P5.2` (`tantra-exec` `95fd78e`)**: Folded `tantra-exec-slicer` into `tantra-exec-router::slicer` (`10 → 9` crates), preserving `wasm32`-clean `tantra-exec-core` + `tantra-exec-paper`.
  - **`P5.3` (`tantra-runtime` `1ed3517`, `tantra-ui` `cb55d99`)**: Folded `tantra-runtime-client` into `tantra-runtime-api::client` behind opt-in features `client` / `client-blocking` (`default = []`, `reqwest`-free server graph) and enabled `features = ["client"]` for `tantra-cli` and `tantra-tui`.
  - **Completed Plan Cleanup (`gap-tracking.md §4`)**: Retired implemented plan docs `tantra-data/docs/plans/0009` (`c877cef`), `tantra-agent/docs/plans/{0018,0020}` (`35a7e89`), and `tantra-ui/docs/plans/0010` (`cb55d99`), and updated root cross-references (`docs/design/0004`, `docs/plans/0011`, `docs/plans/0015`, `docs/plans/0025`, `docs/plans/README.md`).
  - **Verification**: `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make prod`, `wasm32-unknown-unknown` check (`tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-exec-core`, `tantra-exec-paper`, `tantra-market-finance`, `tantra-ui-core`, `tantra-ui-api-wasm --features browser`), `tantra-ledger` (34 suites + doctests), `tantra-exec` (`router`+`exec` 61 tests + all suites), `tantra-agent` (`dependency_rules` R1–R4 + 55 tests), `tantra-runtime` (`api --all-features` 51/51, `strategy+actors`, `backtest+testing` 57/57, `api-rest` 71 passed / 1 ignored), `tantra-ffi` (`maturin develop --profile prod`, `pytest` 544/544, `tantra-ffi-codegen` 5/5), and `tantra-ui` (`tantra-ui-core` + `tantra-tui` + doctests, plus sequential `tantra-cli` `dossier_cli_test` 3/3, `study_loop_test` 3/3, `live_scan_test` 4/4, and `unit_tests` 46/46 with `.venv` on `PATH`) all green.

## In Progress — Root gap 0010 (end-to-end order idempotency), 2026-12-02

Goal: close root `docs/gaps/0010`. Only `tantra-runtime` gap 0052 remains.

- **Done**:
  - Repo trackers: `tantra-ledger` 0017 (`8e7c7c9`), `tantra-strategies` 0010 (`93cc923`), `tantra-exec` 0005 (`686d92f`, `8ce565e`, `35334df`, `f1dffbd`).
  - Step 1, core id typing: `tantra-core` `85d00dc` (UUID-backed `ClientOrderId` on `OrderRequest`/`OrderAck`/`FillReport`, `AlgoId` on `OrderRequest`/`FillReport`, `OrderRequest::new` and uuid `v4` removed; JSON wire and `domain_schema.json` unchanged). Downstream: risk `6e056f6`, ledger `3ce12a8`, exec `47141d3`, agent `e97bb0e` (replay order ids = UUIDv5 of prompt SHA-256), runtime `c9d7cd7` (`Dispatcher::with_id_seed`), ffi `222adc4`; market and ui needed no change.
  - Step 7, golden vectors: `tantra-core/schema/golden/order_lifecycle_golden.json` (`287982c`), replayed by ledger `df80256`, exec `196482e`, adapters `4525795`.
- **In flight (may be uncommitted in `tantra-runtime`)**: 0052 part 1, `SqlxOrderCorrelationStore` in `tantra-runtime-persistence`. Design: a write-through cache over `InMemoryOrderCorrelationStore`, plus a bounded mpsc to an async `CorrelationWriter`. The port is sync and must never block on Tokio. Adds migration `010_order_correlation` (sqlite + postgres) and `tests/order_correlation_tests.rs`. Check `git -C tantra-runtime status` first. If files are there, finish or verify them: clippy, then that one test binary.
- **Discovery**: no production code builds the actor `Supervisor`, a live broker stream, or `ResilientRouter`; they are test-only. So 0052 has no live composition root to wire into. The scope agreed for the remaining parts is building blocks plus one assembled pipeline with a restart test.

## Immediate Next Step (root gap 0010)

1. Land 0052 part 1 (above).
2. 0052 part 2: `tantra-runtime-persistence`, restore the OMS after a restart. Rebuild an `OrderStateMachine` from `OrderStore` + `FillStore`: open orders, with `exec_ids` taken from stored fills' `trade_id` (`OrderEntry` has pub fields, and `register_order` accepts a built entry). Also produce the `(broker_order_id, status, filled, avg_price)` seed for `ReconcilingStream::seed_known`.
3. 0052 part 3: `tantra-runtime-actors`, let `ExecutionActor` consume broker execution events. Add an `ExecutionMsg` variant fed by a task that drains a `ReconcilingStream`. Fills go through `OrderStateMachine::process_fill`, where `Duplicate` is ignored. Optionally call `ResilientRouter::observe_event`. Then write the gap's restart test: place, kill, restart, replay a fill and a cancel; the fill must be a `Duplicate` and the cancel must reach the owning account.
4. Close `tantra-runtime` 0052 and root 0010: delete both docs, record them in the indexes, trim this section.

Process rules for this batch (the user had to kill 19 leftover background tasks):
- Run subagent cargo commands in the foreground, one per Bash call.
- Never run `cargo test --workspace` or `make test` in `tantra-runtime`. Run api-rest test binaries one at a time.
- Stop with TaskStop any agent that hands back while its own background work is still running.
- Commit with explicit file lists; `git add -u` is denied.

## Prior Batches (2026-11-28..2026-12-02, collapsed per `.agents/rules/handoff-hygiene.md`)

- **Plan `0025` Phases 0–4 (Tier A: `72 → 57`, 2026-12-01..02)**: Phase 0 (`tantra-runtime` `dc8aa6e`), Phase 1 (`tantra-market` `10 → 7`: `115e40e`/`9f8f9b3`, `tantra-runtime` `9e6cfeb`, `tantra-agent` `f2aae91`), Phase 2 (`tantra-agent` `18 → 14`: `c0f767a`, `tantra-runtime` `1f4107b`, `tantra-ui` `b26dc04`), Phase 3 (`tantra-runtime` `12 → 10`: `6bbf0a5`, `tantra-agent` `fc3cbd1`), Phase 4 (`tantra-ui` + WASM `11 → 5`: `tantra-ui` `fbe6bd6`, `tantra-ui-web` `30982b9`).
- **StockMojo-Inspired `Options Lab` & `Futures Lab` Dual-Mount Atomic Suite (`tantra-ui-web`, 2026-11-30)**: Pure-`Decimal` `options-lab.ts` + `futures-lab.ts`, 16 Atomic Design components, and upstream provider gaps `tantra-data 0037`, `tantra-market 0020`, `tantra-runtime 0046`.
- **Root Plan `0024` Phases 0–2 (2026-11-28..30)**: Landed `tantra-core` v12 (`f09f7ef`), `tantra-data` (`e2a8465`/`07d148e`), `tantra-ledger` (`ebe0c4f`/`95e7f15`/`fe0d650`), `tantra-risk` (`86f765d`/`191ee34`), `tantra-market` (`b582ae5`/`b35712d`/`eca937b`), `tantra-exec` (`cebb4ba`/`5a2f242`), `tantra-agent` (`plan 0022`), and `tantra-runtime` (`plan 0014`).

## Immediate Next Step
1. Continue **Root Plan `0025` Phase 6 (`50 → 44` crates)** or **Root Plan `0024` Phase 3 & Phase 4**:
   - **Plan `0025` Phase 6** *(after Plan `0019 P2.2`)*: Revise ADR `0001 §4.2` + `.agents/rules/architecture-and-coupling.md` §2.4, relocate `tantra-agent/src/memory/` into `tantra-agent-core::memory`, delete duplicated facade files, and retire the 6 zero-consumer umbrella facade crates (`tantra-market`, `tantra-exec`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui`); then retire Plan `0025`.
   - **Plan `0024` Phase 3**: `tantra-ffi` Plan `0006` (`v12` wheel codegen + portfolio/dossier/cashflow bindings) and `tantra-strategies` Plan `0007` (UC1–UC3 runnable manifests).
   - **Plan `0024` Phase 4 (`tantra-ui-web` Plan `0019` Phases 1, 2 & 3B + `tantra-ui` Plan `0012`)**: Build the UC1–UC3 `ResearchDossier` Atomic Design workbench (`gap 0088`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo test binaries sequentially (including per-bin `--test` batches on `tantra-cli`, with `.venv/bin` on `PATH` for `test_run_ask_backtest_synthesis`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
