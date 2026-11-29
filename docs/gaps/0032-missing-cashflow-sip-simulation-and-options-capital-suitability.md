# 0032 — Missing recurring cash-flow (SIP) simulation, XIRR, and small-capital options suitability gate

**Status**: open
**Provider / Owning Repos**: `tantra-core` (`0011`, `0012` — closed `f09f7ef`, see [closed index](../../tantra-core/docs/gaps/README.md)), `tantra-ledger` (`0024` — closed `95e7f15`/`fe0d650`, see [closed index](../../tantra-ledger/docs/gaps/README.md)), `tantra-risk` (`0016` — closed `86f765d`, see [closed index](../../tantra-risk/docs/gaps/README.md)), `tantra-market` (`0017` — closed `b35712d`/`eca937b`, see [closed index](../../tantra-market/docs/gaps/README.md)), `tantra-exec` (`0013` — closed `cebb4ba`/`5a2f242`, see [closed index](../../tantra-exec/docs/gaps/README.md)), `tantra-runtime` (`0042` — closed `5db4e57`/`5b5634c`/`e0929cd`/`8b80f48`, see [closed index](../../tantra-runtime/docs/gaps/README.md); follow-ups [`0044`](../../tantra-runtime/docs/gaps/0044-cashflow-backtest-follow-ups.md)), `tantra-data` (`0035` — closed `e2a8465`, see [closed index](../../tantra-data/docs/gaps/README.md))
**Master Plan**: [`docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`](../plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md)

## What's missing

1. **No recurring cash-flow (`CashFlowSchedule` / SIP) optimizer, backtester, or `XIRR`**:
   - `tantra-ledger-allocation::mpo` solves unit-simplex weights ($\sum w_i = 1$) over a closed capital pool with zero external inflows and no discrete whole-share carry-forward cash.
   - `tantra-runtime-backtest` and `tantra-exec-paper` initialize a single `initial_cash` balance and cannot inject `24 × ₹10,000` monthly IST contributions or compute money-weighted `XIRR` (`MWRR`) alongside `TWRR` in `tantra-ledger-performance`.
2. **No small-capital options feasibility & fee-drag suitability gate (`₹10,000` use case)**:
   - Nothing deterministically evaluates `contract_lot_size × ask_price <= budget`, hedged vertical-spread margin vs naked-short SPAN margin, round-trip statutory + flat brokerage fee drag (`₹40` + STT/GST bps against `₹10,000` capital and option premium), theta bleed per day, or break-even move % vs ATM IV `1σ` expected move before proposing or staging an options trade.
   - Local lakehouse lacks NSE F&O bhavcopy contract master + lot sizes (`tantra-data` gap `0035`), leaving `fo_contracts` / `options_chain` empty unless live broker feeds are connected.

## Why

Existing allocation, backtest, and `TradePlanner` engines were scoped around single lump-sum equity/intraday runs rather than multi-year monthly savings schedules (`UC3`) or micro-capital F&O suitability (`UC2`).

## How to close it

1. **L0 (`tantra-core` gaps `0011`, `0012`) — done (`tantra-core` `f09f7ef`)**: Define `CashFlowSchedule`, `OptionsCapitalCheck`, `SuitabilityVerdict`, `ResearchDossier`, and `FeeSchedulePort`.
2. **L1 (`tantra-ledger` gap `0024`, `tantra-risk` gap `0016`)**: Implement `multi_period_cashflow_optimize` + exact-`Decimal` `xirr` in `tantra-ledger` (**done 2026-11-28**, `95e7f15`/`fe0d650`), and `OptionsSuitabilityGate` in `tantra-risk` (**done 2026-11-28**, `86f765d`).
3. **L2 (`tantra-market` gap `0017`, `tantra-exec` gap `0013`)**: Expose canonical `FeeSchedulePort` + multi-leg exact-`Decimal` option payoff/break-even grid in `tantra-market` (**done 2026-11-28**, `b35712d`/`eca937b`), and `PaperExchange::deposit_cash` + basket/spread margin sequencing in `tantra-exec` (**done 2026-11-28**, `cebb4ba`/`5a2f242`).
4. **L3B & L6 (`tantra-runtime` gap `0042`, `tantra-data` gap `0035`, `tantra-strategies` gap `0019`)**: Add scheduled cash-flow backtesting in `tantra-runtime-backtest`, F&O lot/master + sector projections in `tantra-data`, and runnable SIP/swing + defined-risk spread manifests in `tantra-strategies`.
