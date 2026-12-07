# 0019 — Calendar, instrument master and corporate-action single sources

**Status**: open (`tantra-ledger 0014`, `tantra-data 0030/0034`, and `tantra-adapters 0012` closed; `tantra-core 0006/0007`, `tantra-market 0015` & shared Rust/wheel consolidation remain)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: duplication · **Severity**: medium
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

Three reference-data domains each have several sources. Calendars: `tantra-core` `TradingCalendar` (fixed UTC offset, one unvalidated session per date, no day navigation) versus `tantra-market-finance` `MarketCalendar`, `tantra-agent-chat-tools` `CalendarReader`, `tantra-runtime-api-rest` `RuntimeNseCalendar`, and `tantra-ffi/python/tantra/calendar.py`; two holiday sources (static tables versus data-ingested). `PriceBand` is also duplicated in `tantra-market-finance/src/rules.rs:15`. Instrument master: the market normalizer indexes by bare symbol and empty-string token, while Python now resolves via `tantra-data` (`InstrumentMasterStore`) and `tantra-adapters` (`CatalogInstrumentResolver`). Corporate actions: `tantra-data` keeps `corporate_actions.py`, and adjustment lives in the normalizer.

| Repo tracker | Severity | What it covers |
|---|---|---|
| ~~[tantra-ledger 0014](../../tantra-ledger/docs/gaps/README.md#closed-gaps)~~ | ~~critical~~ ✅ closed 2026-11-25 | Scoped `CorporateAction`, `ActionId` idempotency, rupee `Money` dividends, unique demerger lot IDs |
| ~~[tantra-adapters 0012](../../tantra-adapters/docs/gaps/README.md#closed-gaps)~~ | ~~high~~ ✅ closed 2026-12-06 (`0aae3ad`) | `InstrumentResolver` / `CatalogInstrumentResolver` resolves canonical `EXCH:SYMBOL` to wire tokens across all 7 brokers |
| ~~[tantra-data 0030, 0034](../../tantra-data/docs/gaps/README.md#closed-gaps)~~ | ~~medium~~ ✅ closed 2026-12-06 | NSE holidays / CA / instrument master (`DuckDbInstrumentMasterStore`) unified in `tantra-data` |
| [tantra-market 0015](../../tantra-market/docs/gaps/0015-instrument-master-keying.md) | high | Instrument master keyed by bare symbol / empty token |
| [tantra-core 0006](../../tantra-core/docs/gaps/0006-canonical-priceband-and-calendar-trait.md) | medium | Duplicated `PriceBand` and calendar traits across four repos |
| [tantra-core 0007](../../tantra-core/docs/gaps/0007-calendar-session-model.md) | medium | Fixed UTC offset, single session per date, no navigation |

## Why

A split or bonus applied to the wrong instrument (or twice on replay) corrupts lot quantities and cost basis, and everything downstream (PnL, tax, margin). Two calendars disagreeing about a holiday or special session make a strategy trade on a closed day in one surface and not another. A symbol collision in the master routes an order to the wrong token. These are correctness bugs in reference data that every repo trusts.

## How to close it

1. `tantra-core`: one calendar trait and session model (multi-session, IST-correct), one `PriceBand`; define `CorporateAction` and the adjustment factor type (0006, 0007).
2. ~~`tantra-ledger`: scope corporate actions by instrument and make application idempotent (0014 ✅ 2026-11-25)~~.
3. `tantra-market`: key the instrument master by `(exchange, segment, token)` with alias resolution; one Rust resolver (0015).
4. `tantra-data`: lakehouse-fed holidays, corporate actions & master done (`0030`, `0034`, plan `0007` ✅ 2026-12-06); wire behind core/wheel ports once `tantra-core` 0006/0007 + `tantra-ffi` land.
5. ~~`tantra-adapters`: resolve through `InstrumentResolver`; no raw broker ids past the ACL (0012 ✅ 2026-12-06)~~; re-target to wheel resolver in Wave 4 if desired.
6. Delete the finance/chat-tools/runtime calendar copies and the finance `PriceBand`.
7. Golden vectors: holiday/session table, split/bonus sequences with expected lot results, alias-resolution table.

**Verification**: golden tests in core, ledger and data; replay-twice idempotency test for corporate actions; `cargo clippy --all-targets -- -D warnings`; `pytest -q`.

## Related

- Root plan [0021](../plans/0021-workspace-design-review-2026-11.md); relates to 0019 P4.1 (cost tables) only incidentally.
- Other root gaps: 0014 (closed), [0018](0018-lakehouse-manifest-ref-contract.md).
