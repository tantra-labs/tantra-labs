# 0032 — Missing recurring cash-flow (SIP) simulation, XIRR, and small-capital options suitability gate

**Status**: open
**Provider / Owning Repos**: `tantra-core` ([`0011`](../../tantra-core/docs/gaps/0011-research-dossier-and-verification-receipt-contracts.md), [`0012`](../../tantra-core/docs/gaps/0012-cashflow-schedule-and-options-feasibility-types.md)), `tantra-ledger` ([`0024`](../../tantra-ledger/docs/gaps/0024-cashflow-aware-discrete-mpo-and-xirr-metrics.md)), `tantra-risk` ([`0016`](../../tantra-risk/docs/gaps/0016-options-capital-lot-and-fee-drag-suitability-gate.md)), `tantra-market` ([`0017`](../../tantra-market/docs/gaps/0017-single-source-fee-and-options-breakeven-calculator.md)), `tantra-exec` ([`0013`](../../tantra-exec/docs/gaps/0013-paper-scheduled-deposits-and-multileg-margin-sequencer.md)), `tantra-runtime` ([`0042`](../../tantra-runtime/docs/gaps/0042-scheduled-cashflow-and-multi-asset-rotation-backtest.md)), `tantra-data` ([`0035`](../../tantra-data/docs/gaps/0035-nse-fno-contract-lot-and-sector-benchmark-projections.md))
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

1. **L0 (`tantra-core` gaps `0011`, `0012`)**: Define `CashFlowSchedule`, `OptionsCapitalCheck`, `SuitabilityVerdict`, `ResearchDossier`, and `FeeSchedulePort`.
2. **L1 (`tantra-ledger` gap `0024`, `tantra-risk` gap `0016`)**: Implement `multi_period_cashflow_optimize` + exact-`Decimal` `xirr` in `tantra-ledger`, and `OptionsSuitabilityGate` in `tantra-risk`.
3. **L2 (`tantra-market` gap `0017`, `tantra-exec` gap `0013`)**: Expose canonical `FeeSchedulePort` + multi-leg exact-`Decimal` option payoff/break-even grid in `tantra-market`, and `PaperExchange::deposit_cash` + basket/spread margin sequencing in `tantra-exec`.
4. **L3B & L6 (`tantra-runtime` gap `0042`, `tantra-data` gap `0035`, `tantra-strategies` gap `0019`)**: Add scheduled cash-flow backtesting in `tantra-runtime-backtest`, F&O lot/master + sector projections in `tantra-data`, and runnable SIP/swing + defined-risk spread manifests in `tantra-strategies`.
