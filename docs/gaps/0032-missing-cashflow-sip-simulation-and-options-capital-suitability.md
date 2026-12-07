# 0032 — Missing recurring cash-flow (SIP) simulation, XIRR, and small-capital options suitability gate

**Status**: open (`tantra-core 0011/0012`, `tantra-ledger 0024`, `tantra-risk 0016`, `tantra-market 0017`, `tantra-exec 0013`, `tantra-runtime 0042`, `tantra-data 0035–0037`, `tantra-strategies 0019/0021` closed; follow-ups `tantra-runtime 0044/0056`, `tantra-ledger 0027`, `tantra-core 0014`, `tantra-ui 0015`, `tantra-ui-web 0093` remain)
**Provider / Owning Repos**: `tantra-core` (`0011`, `0012` — closed `f09f7ef`, see [closed index](../../tantra-core/docs/gaps/README.md)), `tantra-ledger` (`0024` — closed `95e7f15`/`fe0d650`, see [closed index](../../tantra-ledger/docs/gaps/README.md)), `tantra-risk` (`0016` — closed `86f765d`, see [closed index](../../tantra-risk/docs/gaps/README.md)), `tantra-market` (`0017` — closed `b35712d`/`eca937b`, see [closed index](../../tantra-market/docs/gaps/README.md)), `tantra-exec` (`0013` — closed `cebb4ba`/`5a2f242`, see [closed index](../../tantra-exec/docs/gaps/README.md)), `tantra-runtime` (`0042` — closed `5db4e57`/`5b5634c`/`e0929cd`/`8b80f48`, see [closed index](../../tantra-runtime/docs/gaps/README.md); follow-ups [`0044`](../../tantra-runtime/docs/gaps/0044-cashflow-backtest-follow-ups.md), [`0056`](../../tantra-runtime/docs/gaps/0056-parameterized-portfolio-backtest-and-rebalance-api.md)), `tantra-data` (`0035`–`0037` — closed `e2a8465`/`198ecf9`/`ddceccc`, see [closed index](../../tantra-data/docs/gaps/README.md)), `tantra-strategies` (`0019`, `0021` — closed `cccff4e`/`bda1ef0`, see [closed index](../../tantra-strategies/docs/gaps/README.md))
**Master Plan**: [`docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`](../plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md)

## What's missing

1. **Remaining recurring cash-flow (`CashFlowSchedule` / SIP) follow-ups**:
   - Core/ledger/runtime/strategies Wave 4 alignment (`tantra-core 0014` dynamic lot cadences, `tantra-ledger 0027` full-pool rebalance pruning, `tantra-runtime 0044`/`0056` parameterized portfolio backtest API, `tantra-ui 0015` WASM bindings, `tantra-ui-web 0093` client cutover).
2. **Small-capital options feasibility & fee-drag suitability gate (`₹10,000` use case)**:
   - Core/risk/market/exec/data/strategies implementations landed; end-to-end verification tracked in [0033](0033-research-risk-and-basket-verification.md).

## Why

Existing allocation, backtest, and `TradePlanner` engines were scoped around single lump-sum equity/intraday runs rather than multi-year monthly savings schedules (`UC3`) or micro-capital F&O suitability (`UC2`).

## How to close it

1. **L0 (`tantra-core` gaps `0011`, `0012`) — done (`tantra-core` `f09f7ef`)**: Define `CashFlowSchedule`, `OptionsCapitalCheck`, `SuitabilityVerdict`, `ResearchDossier`, and `FeeSchedulePort` (follow-up `0014` open).
2. **L1 (`tantra-ledger` gap `0024`, `tantra-risk` gap `0016`) — done (`95e7f15`/`fe0d650`, `86f765d`)**: `multi_period_cashflow_optimize` + exact-`Decimal` `xirr`, and `OptionsSuitabilityGate` (follow-up `ledger 0027` open).
3. **L2 (`tantra-market` gap `0017`, `tantra-exec` gap `0013`) — done (`b35712d`/`eca937b`, `cebb4ba`/`5a2f242`)**: Canonical `FeeSchedulePort` + multi-leg option payoff/break-even grid, and `PaperExchange::deposit_cash` + basket/spread margin sequencing.
4. **L3B & L6 (`tantra-runtime` `0042` ✅, `tantra-data` `0035`–`0037` ✅, `tantra-strategies` `0019` ✅ & `0021` ✅)**: Scheduled cash-flow backtesting, F&O contract master / tick-size / freeze-qty / continuous OI & CAS projections, and runnable `alpha30_equal_weight_lot_sip` + defined-risk spread manifests all landed; complete remaining `runtime 0044`/`0056`, `ui 0015`, and `ui-web 0093` in Wave 3/4.
