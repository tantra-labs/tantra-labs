# HANDOFF — tantra-labs

**Status**: backlog checked against the code; one ordered plan for all open work: [`0027`](../docs/plans/0027-backlog-burn-down.md).
Date: 2026-12-24 · Workspace: `tantra-labs`

## Latest batch: Elephant-Club 1m-Anchor Chart Modes & Reverse-Engineering Fitter (2026-12-24)

- Added 1m-anchored Elephant-Club zone modes (`club_1m_ore`, `club_1m_percentile`, `club_1m_pdhl`) with `requireFirst1mClose` + `PDH`/`PDL`/`PDC` support alongside `footprint_v4` (`tantra-ui-web`: `elephant-edge-overlay.ts`, `overlay-scene.ts`, `chart-indicators.ts`, `ChartCanvas.tsx` live `1m` anchor fetch on `5m`/`15m`/`1H`, `369/369` node tests, `tsc`, `eslint`, `next build` green).
- Added pure-Python reverse-engineering fitter `scripts/reverse_engineer_elephant_club.py` (`--template`, `--input`, `--self-test`, `ruff` + `mypy --strict` green) to fit exact closed-source Elephant-Club TradingView zone bounds from 3–5 session observations.

## Prior batch: schema v22 (2026-12-24)

- Plan 0027 step 9 done (core plan 0008, closed): `TaxLot.cost_basis: Money`, typed `Decision::PlaceOrder` (`instrument: InstrumentId`, checked `AlgoId`; legacy `symbol` reads as NSE), `CommodityClass` on `FeeEstimateRequest`. Core `5d0336f` freezes v22; every consumer migrated (commits: plan 0027 §1.4). Model prompt asks for `instrument "EXCHANGE:SYMBOL"`.

## Prior batch: Elephant Edge v4 Footprint & Regime Upgrade (2026-12-24)

- Deep research + forensic audit diagnosed why Elephant Edge stalled around Sharpe ~0.55 (AlgoBing asymmetric percentile bands vs. Elephant Club Base+Explosive Supply/Demand + Plus-2 breakouts, overlapping positions, doji leakage, unannualized t-stat Sharpe, and Python `OI×Gamma`/signed-excursion bugs).
- **Modified across repos**:
  - `tantra-market`: Added `IndicatorSpec::Adx`, `ElephantFootprintExtractor`, `ElephantFootprintSignalFilter` (first-touch revisit + exact Plus-2 breakout + EMA/ADX/RSI regime gate + opposing R:R filter), doji-safe `RejectionWickFilter`, non-overlapping `OuterBufferStopPolicy` + directional `PartialAndTrail`, annualized daily-equity Sharpe, and live OI-wall snapping in `StrategyLoopKernel` (`pipeline_unit`, `elephant_zones_unit`, `make prod` green).
  - `tantra-strategies`: Added `ElephantFootprintExtractor` (`sdk/primitives.py`), upgraded `ElephantEdgeStrategy` (20-session window, EMA trend gate, exact Plus-2 extreme breaks, opposing R:R filter, `OI×Gamma` GEX, MTD mid-month stretch, signed-excursion stagnation/trailing stops; `ruff`, `mypy --strict`, full `pytest` green).
  - `tantra-runtime`: Wired `ElephantFootprintExtractor`/`ElephantFootprintSignalFilter`, intraday minute-bar loading, and non-overlapping stops in `strategy_loop.rs` / `strategy_runner.rs` (`cargo fmt --check` clean; build blocked by pre-existing `tantra-core` v22 `AlgoId` migration mismatch in `tantra-exec-core/src/executor.rs:596`).
  - `docs/research/elephant-edge-strategy.md`: Added §9 empirical NSE lakehouse ablation (`NIFTYBEES 5m` Sharpe `-2.42 -> +0.96`, MaxDD `81.51R -> 5.10R`).
  - `tantra-ui-web`: Fixed Screener Technicals `PivotLevelsBar` (`technicals.ts`); renamed `EE 3.0 Zones` -> `EE v4 Zones` and wired `ChartCanvas` + `overlay-scene.ts` to per-session `computeElephantFootprintOverlay` (`S1–S3` / `R1–R3`, non-overlapping, no cross-day carry-forward); added automatic missing time-series download trigger, notification, and continuous polling (`bars-autoload.ts`); kept all 16 Research internal study tabs always visible and moved `Given Symbol` to the top header bar next to `Asset Universe` in `ExperimentalAnalysisTab` (`tsc`, `eslint`, `368/368` node tests, `next build` green).

## Prior batch: unsubmitted order claims (2026-12-24)

- Runtime 0066 closed (`fd43717`): `order_ledger.submitted` (migration 026) is false until the first save; a retry inside a 2-minute lease gets 409 `claim_unconfirmed`, after it the abandoned claim is taken over and placed once. Live-venue broker lookup before re-placing: runtime 0053.

## Prior batch: private risk-engine state (2026-12-23)

- Plan 0027 step 6 done (`tantra-risk` 0011 closed, `13804f3`): engine fields are private; resume, reduce-only and registry changes exist only as audited `*_by(operator, now)` calls returning a `StateChange`. `PUT /trading-state` answers 409 `limit_halt_in_force` for `active`/`reducing` during a daily-loss or order-to-trade halt unless `override_limit_halt: true` (operator's decision, runtime `32a9ce7`). Python risk methods take `operator` and `ts_iso` (ffi `39f94b5`). Leftovers closed 2026-12-23 (risk 0018).

## Earlier batches (2026-12-22)

- Steps 1–5 of plan 0027: daily-loss limit, synthetic OCO stops, recovered fills, durable order state, PostgreSQL suite. Details and commits: plan 0027 §1.4. Open operator question (§3): keep both SQLite and PostgreSQL?

## Prior batch: backlog audit (2026-12-21)

- Every open gap and plan was compared with the code. 19 gaps and 13 plans were closed, merged or retired; five new gaps filed. `python3 scripts/check_backlog.py` must say OK: it compares the open documents with plan 0027 and with each index.
- **Safety finding** (fixed 2026-12-22): the daily-loss limit could not trip and daily risk counters never reset (`tantra-runtime` 0059, provider `tantra-risk` 0009).
- Plans `0000` and `0021` are replaced by `0027`. Full text of the removed documents: git `197c9d4`.

## Immediate next step

1. Plan 0027 steps 0–6 and 9 are closed, and the ledger part of step 10 (ledger 0021, exact demerger and flooring basis: ledger `c19ae7e`) (records: plan 0027 §1.4). Next: rest of step 10 (risk 0012 re-key on `AlgoId`, a public API change used by exec, runtime, ffi and agent; runtime 0058 demerger caller and holding product type). Step 7 (root 0027, plan [`0028`](../docs/plans/0028-broker-session-gateway-and-static-egress.md)) deferred by the operator; decided: lease in SQLite, first broker Dhan read-only, every process through the gateway (separate data keys: `docs/future/`), and on a failed lease renew new orders stop at once while cancels go out until the lease expires.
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
