# HANDOFF — tantra-labs

**Status**: one ordered plan for the backlog: [`0027`](../docs/plans/0027-backlog-burn-down.md). In flight: plan [`0033`](../docs/plans/0033-equity-series-canonical-instrument-ids.md).
Date: 2026-12-28 · Workspace: `tantra-labs`

## In flight: plan 0033 — one canonical cash-equity instrument id (2026-12-28)

- **Why**: web-UI rebalance over an index universe failed with `no_mark` for every member. `tantra-data` reference projections (index membership, classifications, fundamentals, block deals) store `NSE:RELIANCE-EQ` (data contract `lakehouse-v3-snapshot-contract.md`); bars, quotes and broker adapters use `NSE:RELIANCE`.
- **Decision**: the domain id is the bare symbol on the same exchange (`NSE:X-EQ` -> `NSE:X`, `BSE:X-EQ` -> `BSE:X`, never merged). Only `-EQ/-BE/-BZ/-SM` on NSE/BSE are removed. `InstrumentId::try_new` stays lossless; `tantra-core` gets `canonical_listing()` / `try_new_listing()`, applied at the reader and portfolio boundaries.
- **Done**: interim marks retry (`runtime` `f82901c`), plan committed (root `f768c44`).
- **Next**: step 1-2 (core function + membership/classifications readers) under review; step 3 (runtime: canonicalize portfolio positions, rebalance `universe` and projection strings in `market.rs`; remove the interim retries `marks_of_ids` / `closes_for` + `SERIES_SUFFIXES`). Then `make prod` in core, market, runtime, and restart `tantra serve` (the :8000 process started before the last `tantra` build).
- Follow-ups after 0033: ad-hoc suffix strips in `tantra-market-core` broker-key heuristics, `tantra-exec-upstox`, `tantra-ui` `market_feed.rs` can switch to the core function.

## Recently completed (detail in git history and plan 0027 §1.4)

- Plans/gaps indexes trimmed to open items in root and all 15 submodules (2026-12-28); used numbers are listed so none are reused.
- Plan 0027 Phases A–H (steps 0–6, 9–36, 38–46), step 7 (broker session gateway, plan `0028`), and step 8 code items (2026-12-27).
- Alpha-30 flexible rebalancing + Midcap PIT rotation (`strategies` `00ef3a6`, `examples` `ccbe890`).
- Training mdBook Feynman rewrite; Elephant Edge v4 / EE-Club v2 (`docs/research/elephant-edge-strategy.md` §9–10).

## Immediate next step

1. Finish plan 0033 (above).
2. Plan 0027 Phase I (step 8) needs the operator: live Dhan credentials/account/opening cash (`runtime 0053`), NSE price-band comparison (`runtime 0054`), and a watched first live trial (§3). Step 37 phase 3 (Dhan 5-minute bars) is on hold (§4). Operator-only items are in plan 0027 §3 and root gap 0034.

## State worth knowing

- **Live execution** is built and tested, but no broker is connected (`tantra-runtime` 0053). `tantra serve` saves trading halts and refreshes price bands. Broker session lease is in SQLite; first broker is Dhan read-only.
- **Risk gate** (ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)): one shared gate on every order path. A crash of the risk or execution actor halts trading; an audited `resume_global_by` resumes it. Limit halts lift only at the IST day change or through `resume_limit_halts_by` (REST: `override_limit_halt`).
- **REST contract**: `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json` is the only source; clients are generated from it (`scripts/check_openapi_drift.py` must say OK, as must `scripts/check_backlog.py`).
- **Data**: the lakehouse has 5-minute bars only for NIFTYBEES, INFY, RELIANCE. `reference/index_membership/date=2026-12-24` holds `nifty50`, `nifty200_alpha30`, `nifty100`, `niftymidcap150` (members stored as `SYMBOL-EQ`, see plan 0033). `POST /bars/download` is a yfinance stopgap (runtime gap 0067).
- Per-repo detail: each submodule's `.agents/HANDOFF.md`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; build profile is always `prod` (`--profile prod` / `make prod`). Heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`). Use `TMPDIR` under `target/` (`/tmp` is a small tmpfs).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials in `tantra_core::SecretString`; Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; on closure, delete the gap/plan doc and add its number to the index's used list.
