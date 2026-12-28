# 0033 — One canonical instrument id for cash equities (series suffix at the boundary)

**Status**: In Progress (2026-12-28)
**Scope**: `tantra-core`, `tantra-market`, `tantra-runtime`

## Problem

Two id forms are in use for the same cash-equity listing:

- `tantra-data` reference projections (index membership, classifications, fundamentals, block
  deals) store `{SYMBOL}-{SERIES}` (`NSE:RELIANCE-EQ`), per
  `tantra-data/docs/design/lakehouse-v3-snapshot-contract.md` (the `series` is also its own column).
- Bars, quotes, the instrument listing and the Rust broker adapters use the bare symbol
  (`NSE:RELIANCE`), as the `InstrumentId` docs say.

The market-store readers pass the suffixed symbol straight into `InstrumentId`, so raw
series-suffixed symbols cross the anti-corruption layer. Symptom: `POST /portfolios/{id}/rebalance`
over an index universe fails with `no_mark` for every member. The fixes so far were ad-hoc
retries (`tantra-runtime` `marks_of_ids`, `closes_for`), duplicated in several crates.

## Decision

The domain form is the bare symbol **on the same exchange**. Only the series suffix is removed:
`NSE:RELIANCE-EQ` -> `NSE:RELIANCE`, `BSE:RELIANCE-EQ` -> `BSE:RELIANCE`. These stay two
different instruments. The exchange is never changed or merged.

- Suffixes: `-EQ`, `-BE`, `-BZ`, `-SM`, on `Exchange::Nse` and `Exchange::Bse` only.
  NFO/MCX/CDS, `-INDEX`, and hyphenated names (`BAJAJ-AUTO`, `MCDOWELL-N`) are left untouched.
- `InstrumentId::try_new` stays lossless (so the data contract and broker keys keep working).
  A new pure `tantra-core` function does the canonicalization, and it is applied at the boundaries.

## Steps

1. `tantra-core`: `InstrumentId::canonical_listing(&self) -> InstrumentId` and
   `InstrumentId::try_new_listing(exchange, symbol)`, plus `EQUITY_SERIES_SUFFIXES`.
   Tests in `tests/`: idempotence (property), exchange preserved, NSE vs BSE distinct,
   non-equity exchanges untouched, `-INDEX`/hyphenated names untouched, token/ISIN kept.
2. `tantra-market-store`: the index-membership and classifications projection readers build
   ids with `try_new_listing` (the `series` column keeps the series). Update the contract tests.
3. `tantra-runtime`: canonicalize at entry (stored portfolio positions on load, rebalance
   `universe`, projection instrument strings in `market.rs`). Remove the interim retries in
   `portfolio.rs` (`marks_of_ids` suffix retry, `closes_for` + `SERIES_SUFFIXES`). Test: an
   index-style `-EQ` universe that is not held rebalances against bare quotes.

Out of scope (follow-ups, now able to use the core function): the ad-hoc strips in
`tantra-market-core` broker-key heuristics, `tantra-exec-upstox`, and `tantra-ui` `market_feed.rs`.
