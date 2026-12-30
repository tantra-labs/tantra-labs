# HANDOFF — tantra-labs

**Status**: one ordered plan for the backlog: [`0027`](../docs/plans/0027-backlog-burn-down.md).
Date: 2026-12-29 · Workspace: `tantra-labs`

## Recently completed (detail in git history and plan 0027 §1.4)

- Plan 0037 step 51 (L1, 2026-12-30): tantra-risk plan 0005 closed (resting-order `check_modify` closes the price-only notional bypass, stop-trigger band checks, lot/tick `TradingSpec`, fraction concentration, margin/SEBI 50:50 + ADV context, restricted scrips, `KillSwitchScope` Global/Account/Algo/Mcp, per-account loss/rate limits). tantra-ledger plan 0008 closed (`OrderSpec` + full `ReplaceDelta` replace, partial-fill brackets, GTT book, OCO coupling, AMO, trade-time Demat sell blocking, legacy settlement deleted, `&self` account-scoped repositories, margin blocks/collateral/MTF). Runtime wiring of both is tantra-runtime gap 0080 items 3-4. Ledger gap 0031 (FY grandfathering) not done. OpenAPI and clients regenerated.
- Plan 0037 step 50, L0 part (2026-12-30): core plan 0010 Phase 1 done (gap 0024 closed): `OrderVariety`/`OrderLeg`, `TimeInForce::Ttl`, targetable `ModifyRequest`/`CancelRequest`, `OrderRequest.variety`/`disclosed_quantity`, GTT/Super/Smart/convert/margin DTOs and ports. Gap 0025 core part (`BrokerSymbolRef`, `Provenance`, 11-kind `InstrumentKind`, `CorporateAction` hoisted from ledger, `API_VERSION` v1 removed) and gap 0023 core+market part (`dp_charges`, `IndiaFeeSchedule` DP + `estimate_batch_fees`) done; L3/L5 adoption left in those gaps. Core schema v28; OpenAPI and all clients regenerated. `tantra-data` plan 0014 (rest of step 50) not started.
- Categorized, systematic platform & broker API audit and architecture (root plan `0037`, root gaps `0035` and `0036`, 2026-12-30): audited L0–L6 ports/OpenAPI/FFI/UIs, `$HOME/tmp/*` (`openalgo`, `artha`, `FinceptTerminal`, `OpenTerminalUI`, `quantcept-re`, `Trading-R1`, `jesse-strategies`, `secured-finance-app`, `thinkorswim`), and DhanHQ v2 / Zerodha Kite v3 / AngelOne SmartAPI v2; filed coordinated `C1`–`C12` plans and gaps across all 15 sub-repos (scheduled in plan `0027` Steps 50–54).
- Portfolio accounting (root plan 0036, closed): per-trade fees (runtime `078182e`, ui-web `9f102da`), ledger FIFO capital gains by Indian FY (ledger `59d5a41`), `GET /portfolios/{id}/capital-gains` (runtime `c515ee5`), Activity Capital Gains section (ui-web `904fa3c`). Open follow-ups: DP charge (core gap `0023`), grandfathering/tax estimates and `AccountState`'s 365-day rule (ledger gap `0031`), `/reports/tax|fees` (runtime gap `0078`). Risk-tab IV is empty until NSE option contracts and quotes load (tantra-market gap `0028`).
- Rebalance SIP as cash (runtime plan 0019, closed 2026-12-29): `POST /portfolios/{id}/rebalance` takes `sip_amount` (exact cash, never rescaled by `ignore_unaffordable` pruning; runtime `44e27b6`); the web UI sends it instead of basket lots (ui-web `7c1fe1d`, `25ad382`) and shows zero-share names as Skipped (`f783017`). `ignore_unaffordable` judges names against cash + SIP + holdings value (runtime `5b9ff58`); applying a plan clears targets on skipped names (ui-web `9ddefb7`); portfolio state is shared across panels with one runtime load at a time (`947f43e`, `b7d34b6`). Screener Nifty 50 / Alpha 30 filters resolve as named server universes (`3799e90`). Known: `index:nifty50` scans fail while membership still lists `TATAMOTORS` (no instrument); rebalance `execute=true` does not credit SIP cash to the account ledger (UI only previews).
- Plans 0034 (Livermore Market Key) and 0035 (AI strategy builder) proposed with per-repo gaps (core 0021/0022, risk 0020, market 0027, runtime 0076/0077, strategies 0023, agent 0030); on hold in plan 0027.
- Plan 0033 (2026-12-29): one cash-equity id. Reference projections store `NSE:X-EQ`; the domain id is `NSE:X` on the same exchange (`BSE:X-EQ` -> `BSE:X`). `InstrumentId::canonical_listing()` (core `1a3d64d`) is applied by the membership/classifications readers (market `1c30e91`, `c2c2c17`) and at runtime entry (portfolio positions, rebalance/impact bodies, block deals, alert universes; runtime `0a1018d`). Index-universe rebalances now price. Follow-ups: ad-hoc strips in `tantra-market-core`, `tantra-exec-upstox`, `tantra-ui` `market_feed.rs` can use the core function.
- Plans/gaps indexes trimmed to open items in root and all 15 submodules (2026-12-28); used numbers are listed so none are reused.
- Plan 0027 Phases A–H (steps 0–6, 9–36, 38–46), step 7 (broker session gateway, plan `0028`), and step 8 code items (2026-12-27).
- Alpha-30 flexible rebalancing + Midcap PIT rotation (`strategies` `00ef3a6`, `examples` `ccbe890`).
- Training mdBook Feynman rewrite; Elephant Edge v4 / EE-Club v2 (`docs/research/elephant-edge-strategy.md` §9–10).

## Immediate next step

1. Plan 0027 Phase I (step 8) needs the operator: live Dhan credentials/account/opening cash (`runtime 0053`), NSE price-band comparison (`runtime 0054`), and a watched first live trial (§3). Step 37 phase 3 (Dhan 5-minute bars) is on hold (§4). Operator-only items are in plan 0027 §3 and root gap 0034.

## State worth knowing

- **Live execution** is built and tested, but no broker is connected (`tantra-runtime` 0053). `tantra serve` saves trading halts and refreshes price bands. Broker session lease is in SQLite; first broker is Dhan read-only.
- **Risk gate** (ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)): one shared gate on every order path. A crash of the risk or execution actor halts trading; an audited `resume_global_by` resumes it. Limit halts lift only at the IST day change or through `resume_limit_halts_by` (REST: `override_limit_halt`).
- **REST contract**: `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json` is the only source; clients are generated from it (`scripts/check_openapi_drift.py` must say OK, as must `scripts/check_backlog.py`).
- **Data**: the lakehouse has 5-minute bars only for NIFTYBEES, INFY, RELIANCE. `reference/index_membership/date=2026-12-24` holds `nifty50`, `nifty200_alpha30`, `nifty100`, `niftymidcap150` (members stored as `SYMBOL-EQ`; readers return `SYMBOL`). `POST /bars/download` is a yfinance stopgap (runtime gap 0067).
- Per-repo detail: each submodule's `.agents/HANDOFF.md`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; build profile is always `prod` (`--profile prod` / `make prod`). Heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`). Use `TMPDIR` under `target/` (`/tmp` is a small tmpfs).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials in `tantra_core::SecretString`; Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; on closure, delete the gap/plan doc and add its number to the index's used list.
