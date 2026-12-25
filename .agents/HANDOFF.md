# HANDOFF — tantra-labs

**Status**: backlog checked against the code; one ordered plan for all open work: [`0027`](../docs/plans/0027-backlog-burn-down.md).
Date: 2026-12-25 · Workspace: `tantra-labs`

## Latest batch: Feynman training mdBook rewrite, Elephant Edge v4, EE-Club v2, bars download (2026-12-24–25)

- **`docs/training/book/` Feynman Edition rewrite (2026-12-25)**: Rewrote the entire training mdBook (`41` chapters + `SUMMARY.md` + `CONTENT-SPEC.md` + `README.md`) around the **4-Step Feynman Way of Learning** (Plain-English Mental Model → Exact `Decimal` Derivation → Break the Model → Blank-Page Teach-Back & Tantra Verification Lab), expanding coverage with dedicated parts on Instruments, GDP/Inflation/Bonds/Cross-Asset Regimes, Quantitative Analysis (fat tails, cointegration, Fama-MacBeth, walk-forward, Monte Carlo, DSR, VaR/CVaR, Kelly, Risk Parity), and ITPM Institutional Long-Short Portfolio Management while preserving full NISM VIII/XV & CFTe I/II traceability.
- **Pine-ergonomic chart visuals & Python DSL (`0027` Phase H, steps 43–46)**: Filed incremental wire/renderer gaps (`ui 0017`, `runtime 0070`, `ui-web 0095` wiring `OverlayScene` `bar_colors`/`bg_spans`/`fills`/plot styles/shapes/`tables` into already-present `openalgo-charts` primitives) and a multi-phase Python SDK/library plan (`strategies plan 0008`: causal `Decimal` `Series`/`ta`/HTF cursor + fluent `PlotContext` + `VisualSpec` projection).
- **`docs/research/mammoth-footprint-strategy.md` & plan `0027` Phase G**: Added `Mammoth-Footprint` specification (Dynamic Eq line, sweep-resilient separated zones, Research Tab integration, 4-pattern Doji/Pinbar/Engulfing/Slash entry/exit grammar, post-sweep retracement primary + gated Zone-1→Zone-2 breakout, zone-edge / whole-zone SL with Sweep-Shield 1-bar probation, and 3R/5R/7R partial entry/exit ladder) and filed bottom-up DDD/hexagonal gaps (`core 0019`, `market 0026`, `runtime 0069`, `strategies 0022` in `0027-backlog-burn-down.md` steps 39–42).
- Elephant Edge v4 and Club 1m zones with causal option-chain history: market `f567f25`, runtime `4e6a13f`, strategies `27f0a01`, docs `f6f4aea`; results in `docs/research/elephant-edge-strategy.md` §9–10; fitter `scripts/reverse_engineer_elephant_club.py`. EE-Club v2 package (Decimal-only, Pine, tests): strategies `0fa3b6f`.
- `POST /bars/download` is a bounded stopgap over a yfinance subprocess (runtime `04dcc1d`, gap 0067); the real source is tantra-data plan 0013 (Nifty 100 + Midcap 150, Dhan 5-minute bars; plan 0027 step 37). The lakehouse has 5-minute bars for only NIFTYBEES, INFY and RELIANCE. Membership exports now merge into the previous snapshot (data 0039 closed); `reference/index_membership/date=2026-12-24` holds `nifty50`, `nifty200_alpha30`, `nifty100`, `niftymidcap150`. `tantra-ingest <dataset> --root` now reaches the handler; compaction (Rust `compact_v3` and Python `compact`) labels `asset_class=equity`, and `tantra-catalog drop --asset-class X` removes mislabelled entries (repair respects it). Left in step 37: phase 3 (Dhan credentials), then runtime 0067. Step 38 done: `PatternAnalyzer` no longer repaints confirmed patterns; the strategy-runner metrics test trades again. Step 11 done: instrument lot, tick and strike are exact `Decimal` end to end (market `3017d7b`, runtime `3ab08cc`).
- Known failing tests in tantra-ledger, failing before and after step 15's last changes and not yet filed: `portfolio_event_log_tests::golden_vector_v1` and the `portfolio_demerger_rounding_tests::entitlement_and_basis_conserved` proptest.
- Known failing tests (plan 0027 step 38): market 0025 (`chart_patterns_causal` proptest seed, `PatternAnalyzer` repaint) and runtime 0068 (`strategy_loop` metrics test finds no trades since the v4 extractor).

## Prior batches (2026-12-21 to 2026-12-24)

- Plan 0027 steps 0–6 and 9, the ledger part of step 10 (ledger 0021, `c19ae7e`), private risk-engine state (risk 0011), unsubmitted order claim lease (runtime 0066). Commits: plan 0027 §1.4. `python3 scripts/check_backlog.py` must say OK.

## Immediate next step

1. Plan 0027 steps 0–6, 9–14 and 38 are closed (records: plan 0027 §1.4). Step 10 closed 2026-12-25 with core plan 0009 (schema v23, product on orders and fills; ffi `07d8348`); phase B full suites run once when phase B closes. Step 12 closed 2026-12-25 (ledger 0018: journal currency and one transaction type, ledger `8091ec3`, runtime `03110e8`; ledger 0020 item 5). Step 13 closed 2026-12-25, re-scoped by the operator (ledger 0019 closed; the OMS restore keeping pending cancel and replace flags is runtime 0071, step 8). Step 14 closed 2026-12-25 (runtime 0061 signed risk and impact; ledger 0027 stale marks; ledger 0020 closed: lots record product and threshold). Step 15 closed 2026-12-25 (ledger 0029; core 0007, market 0015, exec 0018/0020, ui 0016; runtime 0058 leftovers per operator decisions: compare by account, paper shorts, saved and replayed paper fills, allotments; runtime 0058 keeps only live adapter fees, step 25; follow-up runtime 0072). Next: the phase B full suites. Step 37 phase 3 is on hold (§4). Step 7 (root 0027, plan [`0028`](../docs/plans/0028-broker-session-gateway-and-static-egress.md)) deferred by the operator; decided: lease in SQLite, first broker Dhan read-only, every process through the gateway (separate data keys: `docs/future/`), and on a failed lease renew new orders stop at once while cancels go out until the lease expires.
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
