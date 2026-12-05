# 0014 — Unified financial enums and position model

**Status**: open
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: duplication · **Severity**: high
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

**Product enums — fixed 2026-12-05** (tantra-core `Product` in `tantra-core`, ledger re-export, exec `ProductCodes` ACL): one canonical `tantra_core::Product {Delivery, Intraday, Normal, Mtf, CoverOrder, BracketOrder}`; ledger `portfolio::Product` is a re-export; exec-core `ProductType` is gone, broker tokens live in the `ProductCodes` trait (lossless-or-`None`/`Rejected`, cover/bracket have no token); journal `ProductType` is a documented charge-segment view (`TryFrom<Product>`, `Normal` has no lossless segment). Legacy serde names (`cnc_delivery`, `Delivery`, ...) still deserialize.

**Position/lot models — fixed 2026-12-05** (tantra-core `957e06d`, ledger `92e26fa`, runtime `6433bb1`, ui-web `889238a`): core owns `TaxLot`, `MatchedLot` and `PositionRecord` (ledger re-exports them); `GET /positions` returns core `PortfolioPosition` (wire `Position` removed; schema key `Position` kept; UI `api-schema.d.ts` regenerated); backtest/paper already on ledger `AccountState`. The wire `PortfolioPosition` in tantra-runtime-api is a distinct account-valued projection for `GET /portfolio/positions` and stays.

**Golden fixture — landed 2026-12-05** (ledger `6c6b81f`, ffi `2ceefd0`/`df20079`): `golden_fill_sequence.json` is consumed by a ledger test and pytest. Python `Position` diverges on 3 of 6 cases (0.01 avg-price quantize; avg zeroed when flat), strict-xfailed and tracked in [tantra-ffi 0014](../../tantra-ffi/docs/gaps/0014-python-position-wheel-binding.md).

**Still open**: step 5 (Python models come from the wheel, i.e. tantra-ffi 0014 + 0006), plus step 6 consumers in backtest/paper tests (runtime) — the fixture exists but only ledger and pytest replay it.

| Repo tracker | Severity | What it covers |
|---|---|---|
| tantra-core 0008 (closed 2026-11-26, [index](../../tantra-core/docs/gaps/README.md)) | medium | `Money::notional` hard-coded INR; no currency-checked arithmetic |
| [tantra-ffi 0006](../../tantra-ffi/docs/gaps/0006-python-fallback-parity-vectors.md) | high | Python copies of Rust domain logic without parity vectors |

- **Unchecked `Money` sums — fixed 2026-11-27**: portfolio snapshot (tantra-runtime `25868fe`), sizing gate (tantra-risk `5f5ef22`), ledger performance aggregates and settlement cash flow (tantra-ledger `fbe6cf7`), `FeeBreakdown::total()` and `Exchange::currency()` (tantra-core `688da93`), venue currency in exec (`76abc88`), ui wasm (`997dd80`), backtest fees and journal 422s (tantra-runtime `da0934e`), research fee totals (tantra-agent `d3dbeac`).

## Why

Duplicate position logic in backtest and paper means PnL differs from the ledger for the same fills. Binding rules: `.agents/rules/interface-first-and-modularity.md` §1.4 (do not fork order/position types) and the single-source DTO rule in `AGENTS.md` §3.

## How to close it

1. `tantra-core`: (`Product` done) define one canonical `Position`, `TaxLot` (typed `LotId`) and currency-checked `Money` (done: core 0008); derive wire DTOs with `schemars` (0008).
2. `tantra-ledger`: `PositionRecord` and journal `ProductType` become views over the core types; `Portfolio::apply_fill` is the only position-mutation path.
3. ~~`tantra-exec` product ACL~~ — done (`ProductCodes`).
4. `tantra-runtime`: wire DTO re-exports core types; backtest and paper call `Portfolio::apply_fill` instead of private models.
5. `tantra-ffi`: Python models come from the wheel; keep a thin typed wrapper with parity vectors (0006).
6. Golden fixtures: a fill sequence with expected positions/lots/PnL consumed by ledger, backtest, paper and pytest.

**Verification**: proptest on FIFO lot invariants in `tantra-ledger`; golden fill-sequence tests in each consumer; `cargo clippy --all-targets -- -D warnings`; `pytest -q` in `tantra-ffi`.

## Related

- Root plan [0021](../plans/0021-workspace-design-review-2026-11.md); overlaps 0019 P2.1 (paper/backtest clone) and 0019 P4.5, which covers only the Python models, not the Rust enums or DTOs.
- Other root gaps: 0010 (closed), [0019](0019-calendar-instrument-master-corporate-actions-sources.md).
