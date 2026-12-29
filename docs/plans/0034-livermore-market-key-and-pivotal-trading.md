# 0034 — Jesse Livermore Market Key & Pivotal-Point Trading System

**Status**: Proposed (2026-12-28; on hold in `0027` §4 until scheduled)  
**Target Scope**: `tantra-core`, `tantra-risk`, `tantra-market`, `tantra-runtime`, `tantra-strategies`

---

## 0. Objective

Incorporate Jesse Livermore's concrete trading inputs from *How to Trade in Stocks* (1940) into `tantra-labs` using the L0–L6 hexagonal architecture (`Decimal`-only, zero I/O in domain crates, `wasm32`-ready compute primitives):

1. **Market Key (6-Column Price-Recording State Machine)**: Track `UpwardTrend`, `NaturalRally`, `SecondaryRally`, `DownwardTrend`, `NaturalReaction`, and `SecondaryReaction` using a volatility-normalized (`%` or `ATR`/`ADR%` multiple) reversal threshold instead of fixed 1920s point thresholds.
2. **Pivotal Points (Reversal & Continuation) + Volume**: Detect and record active pivotal price levels on state transitions and trend resumptions, gated by relative volume confirmation (`VolRatio`) and `SplitArtifactGuard` (CA-adjusted bars).
3. **"Sister Stocks" (Industry Group Confirmation)**: Require configurable sector/peer group breadth confirmation before promoting single-stock pivotal breakouts.
4. **Time Element & Pivotal Stops**: Exit via `TIME_STOP` when price fails to advance within $N$ bars of entry, or on close through the pivotal stop level.
5. **Probing, Pyramiding & No Averaging Down**: Enter with an initial probe tranche and add tranches strictly at favorable prices (`fill_price > last_entry` for longs), enforced by an opt-in tactical `NoAveragingDown` pre-trade risk guard.

---

## 1. Per-Repo Gaps

| Order | Repo | Gap | Summary |
|---|---|---|---|
| 1 | `tantra-core` | [`0021`](../../tantra-core/docs/gaps/0021-livermore-market-key-and-pyramid-preset.md) | `MarketKeyState`, `PivotalPointKind`, `PivotalPoint` DTOs + `livermore_pyramid` `TradeManager` preset |
| 2 | `tantra-risk` | [`0020`](../../tantra-risk/docs/gaps/0020-no-averaging-down-tactical-guard.md) | Opt-in `NoAveragingDown` tactical pre-trade guard (scoped away from SIP/rebalancers) |
| 3 | `tantra-market` | [`0027`](../../tantra-market/docs/gaps/0027-livermore-market-key-and-pivotal-pipeline.md) | `MarketKeyEngine`, `PivotalBreakoutFilter`, `PivotalTimeStopPolicy` in `tantra-market-compute::finance::studies::pipeline` |
| 4 | `tantra-runtime` | [`0076`](../../tantra-runtime/docs/gaps/0076-livermore-pivotal-loop-and-pyramid-backtest.md) | `LoopEntryTriggerMode::LivermorePivotal`, `LoopStopPolicyMode::PivotalTimeStop`, pyramid tranche sizing & sector-breadth filter |
| 5 | `tantra-strategies` | [`0023`](../../tantra-strategies/docs/gaps/0023-livermore-market-key-sdk-and-visuals.md) | Pure-`Decimal` `sdk/livermore.py`, `livermore_pyramid` `trade_plan` wiring, and `OverlayScene` visual projection |

---

## 2. Design Guardrails

- **Price-scale normalization**: Never hardcode Livermore's 6-point / 3-point thresholds; parameterize thresholds in `Decimal` as `%` or `ATR`/`ADR%` multiples.
- **CA & Split hygiene**: Require `SplitArtifactGuard` and corporate-action-adjusted daily bars so splits do not trigger false `DownwardTrend` transitions.
- **Risk isolation**: `NoAveragingDown` must be opt-in per strategy/book so passive rebalancing (`EqualWeightLotSipRebalancer`) is unaffected.
- **Out-of-sample validation**: Parameterize reversal threshold, volume multiplier, and time-stop bars for `ParameterSweepRunner` walk-forward testing before live routing.
