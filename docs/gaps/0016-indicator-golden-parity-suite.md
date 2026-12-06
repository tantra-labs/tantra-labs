# 0016 — Indicator golden-parity suite

**Status**: open — golden vectors for SMA/EMA/RSI/Bollinger/MACD/Supertrend live in tantra-strategies (`tools/gen_indicator_golden.py`, `tests/golden/indicator_parity.json`) and are consumed by tantra-market, tantra-ui-api-wasm, tantra-ffi and tantra-ui-web (SMA/EMA/RSI/Bollinger/MACD). Canonical EMA seed is the first value: `Ema::new`/`Macd::new` now default to it (tantra-market e4ed844); the signals pipeline keeps `EmaSeed::Sma` explicitly to preserve `schema/conformance/signals_*.json`. Wheel `Sma`/`Rsi`/`Bollinger`/`Ema`/`Macd`/`Atr`/`Supertrend` delegate to Rust (tantra-ffi 79da89a, b6885d0; wheel Supertrend adopted the Rust/golden semantics). WASM exports Bollinger/MACD/ATR/ADX/Stochastic (tantra-ui 86ef9e0) and `technicals.ts` delegates (tantra-ui-web b1d0f4a, ui-web gap 0094 closed). **Open**: golden vectors now also cover ROC/RMA/HMA/UltimateOscillator/ChandelierExit/Keltner/ParabolicSar (ADX/Stochastic/ATR already had them); wheel Roc/Rma/Hma/Adx/Stochastic/UltimateOscillator/ParabolicSar delegate to Rust, Keltner/Chandelier compose delegated Ema/Atr (divergences fixed: Stochastic flat window 0 -> 50 and earlier %K warm-up, Keltner first-seed EMA and ATR incl. first bar, ParabolicSar algorithm (Rust `with_start`), Roc zero base 0 -> None, Hma root rounded not floored). 16 wheel indicators now share Rust semantics. Remaining Rust twins not delegated: Mfi (Rust uses a Chaikin-style CLV multiplier, not the standard typical-price MFI; Rust needs fixing first), Kst, FisherTransform, Ichimoku, Vwap, Trix, MassIndex, ElderRay, PivotPoints/Cpr (wheel API differs: signal lines, displaced spans, session bands, high/low inputs) = 9-10; batch 1 of the no-Rust-twin set is done: new Rust structs Wma/Dema/Tema/Kama/Lsma/McGinleyDynamic/Vwma/Momentum/AwesomeOscillator/ForceIndex/PriceVolumeTrend/AccumulationDistribution (module `momentum_ind`, since `src/momentum/` is an orphan stub dir) with golden vectors (112 cases total, 12 new indicators x 4 series incl. a zero-volume VWMA stretch) and wheel delegation, so 28 wheel indicators shared Rust semantics after batch 1 (wheel Wma/Lsma no longer carry Decimal-NaN passthrough; Lsma rejects negative offset); batch 2 adds Rust BollingerBandwidth/BollingerPercentB/Envelope(SMA+EMA)/StandardDeviation/ZScore/Covariance/Beta/ChaikinOscillator/VolumeOscillator/EaseOfMovement/ChaikinVolatility (modules `statistics`, `bollinger_derived`, `volume_ind`, `chaikin_volatility`; paired-input Covariance/Beta via `update_pair`, 160 golden cases total, 12 new vector sets) with wheel delegation (wheel ZScore/Covariance/Beta lose the 1e150/non-finite NaN guard, exact Decimal only), so 39 wheel indicators shared Rust semantics after batch 2; batch 3 adds Rust StochRsi/ConnorsRsi/Tsi/Kdj (SMA/EMA/RMA/WMA smoothing)/CoppockCurve/RelativeVigorIndex/ChandeKrollStop and the breadth set AdvanceDeclineLine/McClellanOscillator/Trin/UpDownVolumeRatio/PutCallRatio (modules `stoch_rsi`, `connors_rsi`, `tsi`, `kdj`, `coppock_curve`, `relative_vigor_index`, `chande_kroll_stop`, `breadth`; breadth takes plain Decimal counts/volumes via `update_pair`/`update_breadth`; 212 golden cases total, 13 new vector sets incl. a Kdj EMA/RMA variant and a zero-declines/zero-volume breadth stretch, wheel behaviour unchanged except Kdj J rounds at Rust Decimal precision), wheel delegation done, so 51 wheel indicators now share Rust semantics; 8 wheel indicators still have no Rust twin (counted by file, excluding the Keltner/Chandelier compositions and the Mfi/Kst/Fisher/Ichimoku/Vwap/PivotPoints twins above; separate task; batch 4 in progress by another session); Adx/UltimateOscillator delegate only for equal smoothing lengths / default 7-14-28 horizons; step 1 not needed (`sdk/indicators.py` holds no math; import cycle is `tantra-strategies` gap 0013).
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: duplication · **Severity**: high
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

Indicators and studies exist in three or four places with no common parity suite. The home of the library is Python `tantra-strategies` (`tantra_library`, user decision); the Rust `tantra-market-indicators` crate is the streaming runtime twin. Copies: `tantra-strategies/tantra_strategies/sdk/indicators.py`, `tantra-ffi/python/tantra/indicators/`, TypeScript `tantra-ui-web/src/lib/{screener-indicators,chart-indicators,indicator-lab}.ts` (for example `sma` at `screener-indicators.ts:17`), and `tantra-market-finance/src/studies/*` versus `experimental_analysis.rs`. `tantra-market-indicators` now computes in exact `Decimal` (gap `0009` closed 2026-11-24), TypeScript uses Decimal, and only ATR and CMO are golden-paired (`tests/golden/atr_cmo_tantra_library.json`). No per-repo gap tracker row exists for this family; it is tracked through per-repo plan items.

| Repo tracker | Severity | What it covers |
|---|---|---|
| `tantra-market/docs/plans/0006-design-review-2026-11.md` R3 | high | Rust indicator parity vs `tantra_library`, `DynIndicator`, `Result` constructors |
| `tantra-ui-web/docs/plans/0018-design-review-2026-11.md` R4 | high | Retire TS indicator copies (WASM or REST `/studies`) |
| `tantra-market` gap `0009` (`closed` 2026-11-24) | closed | Zero-floats Decimal migration of `tantra-market-indicators` |

## Why

The same RSI/EMA/Bollinger inputs give different values on the chart, in the screener, in a Python backtest and in the live Rust engine, so a strategy validated in research trades different signals live, and the screener shows hits the chart does not.

## How to close it

1. `tantra-strategies`: `tantra_library` is the reference; fold `sdk/indicators.py` into it.
2. `tantra-strategies`: extend golden vectors beyond ATR/CMO to RSI, EMA, SMA, Bollinger, MACD and Supertrend (warm-up, NaN-gap and constant-series cases), stored as JSON.
3. `tantra-market`: make `tantra-market-indicators` consume those vectors in `tests/` and finish plan 0006 R3 (`DynIndicator`, `Result` constructors).
4. `tantra-ffi`: indicator module becomes a wheel binding or thin wrapper of the Rust crate.
5. `tantra-ui-web`: replace TS indicator code with WASM or the REST `/studies` endpoint (plan 0018 R4); keep only layout code.
6. CI: `tantra-strategies` generates the vectors; `tantra-market` and `tantra-ui-web` fail if their outputs deviate beyond the declared tolerance.

**Verification**: `cargo test -p tantra-market-indicators --test golden --profile prod`, `pytest -q tantra_library`, `npx vitest run`, all reading one fixture set.

## Related

- Root plan [0021](../plans/0021-workspace-design-review-2026-11.md); overlaps 0019 P4.4 (zero-floats indicators — closed 2026-11-24).
- Other root gaps: 0015 (closed).
