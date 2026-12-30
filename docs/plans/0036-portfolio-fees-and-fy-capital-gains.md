# 0036 — Portfolio accounting: per-trade fees and capital gains by financial year

**Status**: Ready for Implementation (2026-12-30)

## 0. Executive Summary & Objective

Portfolio → Activity already shows a running cash balance and exports the ledger as CSV
(`tantra-ui-web` `14b5445`, `178b6c6`). Two accounting pieces are still missing:

1. **Per-trade fees and charges.** Trades are recorded gross. Brokerage, STT, exchange charges, SEBI
   fee, stamp duty and GST are never stored on a trade, so cost basis, P&L and the cash ledger leave
   them out.
2. **Realized capital gains by Indian financial year** (1 Apr – 31 Mar), split into short-term
   (held 12 months or less) and long-term (more than 12 months), with charges in cost and proceeds.

Both are computed by the provider repos (`tantra-market` fee schedule, `tantra-ledger` lot
matching) and served per portfolio by `tantra-runtime`. The UI only displays and stores the results.

## 1. Context & Gaps Covered

What exists (verified 2026-12-30):

- `tantra-core/src/order.rs:469` `FeeBreakdown { brokerage, stt, exchange_charges, gst, stamp_duty,
  sebi_charges }` (all `Money`, no DP field); `FillReport.fee` / `fee_breakdown` (:362, :364).
  `tantra-core/src/ports.rs:356` `FeeSchedulePort::estimate_order_fees(&FeeEstimateRequest)`.
- `tantra-market-compute` `IndiaFeeSchedule::default()` (`finance/india/costs/fee_schedule.rs:73`):
  delivery brokerage 0.03% capped at ₹20, STT 0.1% both sides, stamp 0.015% buy, NSE 0.00297% /
  BSE 0.00375%, SEBI 0.0001%, GST 18% on brokerage + exchange + SEBI. The runtime gets it from
  `tantra-runtime-engine/src/runtime/quant_adapters.rs:30` `india_fee_schedule()`, and the
  rebalance endpoint already uses it for the plan's total `fees`.
- The portfolio document stores `trades: Vec<FillReport>`, so `fee` and `fee_breakdown` already
  persist. The UI's `WireTrade` (`tantra-ui-web/src/lib/portfolio-document.ts:48`) drops them.
- `tantra-ledger` `AccountState::match_lots_for_product` (`src/portfolio.rs:1786`) does FIFO lot
  matching, but `MatchedLot` has no buy/sell dates and no charges; long-term is `> 365` days, which
  is wrong around leap years. `TaxSummary::from_matched_lots` has no FY grouping.
- `/api/v2/reports/tax` and `/reports/fees` read only the caller's default portfolio, pair lots
  naively, and split fees by fixed fake ratios. They are not reused here (gap filed in phase 4).

Out of scope, filed as gaps in the owning repo during the phase that meets them:

- DP charge (₹13.50 + GST per scrip per delivery-sell day): `FeeBreakdown` has no field for it
  (`tantra-core`).
- Grandfathering of pre-31-Jan-2018 holdings and tax-liability estimates (`tantra-ledger`).
- Rewriting the default-portfolio `/reports/tax` and `/reports/fees` (`tantra-runtime`).

## 2. Component Specifications & Phases

Each phase is one subagent (implement on sonnet, review on haiku), run one at a time, with its own
commit. Runtime phases regenerate `schema/openapi.v2.json` and the five generated clients and run
`make -C tantra-runtime prod` and `make -C tantra-ui prod`.

### Phase 1 — `tantra-runtime`: fee breakdowns per order and an estimate route

- Each rebalance `sells[]` / `buys[]` leg gains its fee breakdown (brokerage, stt,
  exchange_charges, sebi_charges, stamp_duty, gst, total), from the same `india_fee_schedule()`
  the plan's `fees` total uses, so the legs sum to `fees`.
- New `POST /api/v2/fees/estimate`: body `{ legs: [{ instrument, side, price, quantity }] }`
  (delivery product, at most 500 legs, positive price and quantity, 422 otherwise) returning
  `{ currency, legs: [{ instrument, side, fee: <breakdown> }] }`. Pure computation, no portfolio
  access.
- Tests in `crates/tantra-runtime-server/tests/`: legs sum to `fees`; estimate matches the schedule
  for an NSE buy and sell; validation negatives.

### Phase 2 — `tantra-ui-web`: store and show fees

- `WireTrade` gains optional `fee` and `fee_breakdown`; `TransactionRecord` gains optional `fees`
  (total) and `feeBreakdown`. Round-trip both through `toPortfolioDocument` / `fromDocument`.
- Applying a rebalance stores each leg's fee on its BUY/SELL. Manual BUY/SELL entries call
  `/fees/estimate`; if the runtime is unreachable the trade is saved without fees and the row says
  so (no silent zero).
- `cash-ledger`: a BUY costs `amount + fees`, a SELL returns `amount − fees`. Activity's Fees column
  shows the total with the breakdown on hover; the CSV gains Fees and per-charge columns.

### Phase 3 — `tantra-ledger`: realized lots with dates and financial years

- Pure FIFO realization over dated delivery fills that keeps, for each matched slice: instrument,
  quantity, buy date, sell date, buy price, sell price, buy charges and sell charges (allocated
  pro rata by quantity), gain net of charges, and long-term flag.
- Long-term means the sell date is after the buy date plus 12 calendar months (chrono month
  arithmetic, so leap years are correct).
- `IndianFinancialYear` value object: the year containing a date, its start and end, and a label
  like `FY 2026-27`. A per-FY summary: short-term gain, long-term gain, proceeds, cost, charges.
- Property tests: realized quantity never exceeds bought quantity; charges are fully allocated;
  FY boundaries at 31 Mar and 1 Apr.

### Phase 4 — `tantra-runtime`: per-portfolio capital gains route

- `GET /api/v2/portfolios/{id}/capital-gains?fy=2026-27` (caller-scoped like the other portfolio
  routes): the financial years that have sales, the chosen year's summary, and its realized lots,
  computed with phase 3 from the document's trades and stored fees.
- Files the `tantra-runtime` gap for the default-portfolio `/reports/tax` and `/reports/fees`.

### Phase 5 — `tantra-ui-web`: capital gains in Activity

- A Capital gains section: financial-year picker, short-term and long-term totals, the realized
  lots table, and CSV export of the chosen year.
