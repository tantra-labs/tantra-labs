# Feynman Course Content Spec

This file is the binding authoring specification for all chapters in
`docs/training/book/src/`. It lives outside `src/` so mdBook never compiles it.

## 1. Pedagogical Spine — The Feynman Way of Learning

Richard Feynman's rule was ruthless: *if you cannot explain an idea simply,
without hiding behind jargon, you do not understand it yet*. Every chapter in
this book is engineered around the **4-Step Feynman Loop**:

1. **Step 1 — Plain-English Mental Model ("Explain It Like I'm 12")**
   Build an everyday analogy or physical/economic intuition *before* introducing
   any formula or technical acronym. Define every technical term on first use.
2. **Step 2 — Derive the Engine (Math & Mechanics from Scratch)**
   Show *why* every term in an equation or market structure exists. Walk through
   a complete numeric worked example using Indian (NSE/BSE/MCX, RBI, G-secs,
   NIFTY, RELIANCE, INFY, USD/INR) and global (US Fed, Treasuries, Brent, S&P)
   instruments, verified in Python with `decimal.Decimal`.
3. **Step 3 — Break the Model (Where Intuition Fails & Myths Die)**
   Stress-test the concept. Expose edge cases, failure modes, retail myths,
   statistical traps, and real-world market friction (short squeezes, convexity
   error, GDP base effects, overfitting, look-ahead bias, broker conflicts).
4. **Step 4 — Blank-Page Teach-Back & Tantra Verification Lab**
   - **Feynman Blank-Page Checkpoint**: 3–4 concrete teach-back prompts asking
     the learner to close the book, explain the mechanism on blank paper, draw
     the causal chain, spot hesitations, and simplify.
   - **Tantra Verification Lab**: Hands-on reproducible Python script using
     verified `tantra` / `tantra_examples` APIs (`Decimal` only) + expected
     output + journal hand-in checklist.
   - **Practice Problems (with Solutions)** + **Self-Check Quiz Table** +
     **Glossary** + **Next Chapter Link**.

## 2. Non-Negotiables

- **Zero-Floats Policy**: Every price, quantity, rate, yield, return, fee,
  margin, P&L, and balance in code MUST use `decimal.Decimal` (from string
  literals, e.g. `Decimal("100.50")`). Never use Python `float` for money.
- **No LaTeX `$` Math**: mdBook has no KaTeX preprocessor installed. Write all
  equations in clean ASCII/Unicode inside fenced code blocks or inline code,
  never `$...$` or `$$...$$`.
- **Verified Tantra APIs Only**: Reference ONLY the verified APIs and scripts
  in §3 below. Do not invent imports or script filenames.
- **Valid Relative Links**: Every internal link and `**Next:**` footer must
  resolve cleanly to a file listed in `src/SUMMARY.md`.

## 3. Verified Tantra API & Examples Cheat Sheet

```python
# --- synthetic data (tantra_examples) ---------------------------------------
from tantra_examples import SampleInstruments, synthetic_bars, trending_bars
bars = synthetic_bars(SampleInstruments.NIFTY50, days=250, seed=42, base_price_paise=24_000)
# bar fields: .instrument, .ts, .open, .high, .low, .close, .volume (Decimal)

# --- legacy indicators: .add(p) -> Decimal | None; .value(); .previous_value -
from tantra.indicators import SMA, EMA, RSI
sma = SMA(20); sma.add(price); sma.value(); sma.crosses_above(other); sma.crosses_below(other)
ema = EMA(10); ema.add(price)
rsi = RSI(14); rsi.add(price)

# --- family indicators: .update(...) -> value object | None until warm-up ----
from tantra.indicators import Macd, Bollinger, Atr, Ichimoku, Adx, Donchian
Macd(fast=12, slow=26, signal=9).update(price)          # -> MacdValue(macd, signal, histogram) | None
Bollinger(period=20, mult=Decimal("2")).update(price)   # -> BollingerValue(upper, middle, lower) | None
Atr(period=14).update(high, low, close)                 # -> Decimal | None
Ichimoku(tenkan=9, kijun=26, senkou_b=52, displacement=26).update(high, low) # -> (span_a, span_b) | None
Adx(di_length=14, adx_smoothing=14).update(high, low, close) # -> AdxValue(adx, plus_di, minus_di) | None
Donchian(period=20).update(high, low)                   # -> DonchianValue(upper, lower) | None

# --- paper trading -----------------------------------------------------------
from tantra.paper import PaperSession
from tantra.instrument import InstrumentId
session = PaperSession(cash=Decimal("1000000"), seed=7)
session.set_market_price(InstrumentId("RELIANCE", "NSE"), Decimal("100"))
session.place_order(inst, "BUY", Decimal("10"), order_type="LIMIT", limit_price=Decimal("100"))
session.advance_to("2023-11-14T22:14:00Z")
session.fills(); session.positions(); session.equity(); session.cash(); session.events()
session.run(strategy, bars)  # -> PaperResult(strategy_name, fills, equity_curve)

# --- strategy + backtest -----------------------------------------------------
from tantra import Strategy, Parameter, run
class MyStrategy(Strategy):
    def on_start(self): ...
    def on_bar(self, bar): self.buy("NSE:RELIANCE-EQ", 10)
run(MyStrategy(), bars)  # -> BacktestResult(bars_processed, orders_filled, events, refusals)

# --- quant -------------------------------------------------------------------
from tantra.quant import returns, mean, std_dev, covariance_matrix, ols, solve_linear_system

# --- options -----------------------------------------------------------------
from tantra.options import bs_price, bs_greeks, implied_volatility, OptionChain, OptionContract, OptionKind, OptionStyle
bs_price(spot=..., strike=..., expiry=..., rate=..., vol=..., kind="call", style="european")
bs_greeks(spot=..., strike=..., expiry=..., rate=..., vol=..., kind="call")
implied_volatility(price, spot=..., strike=..., expiry=..., rate=..., kind="call")

# --- portfolio strategy ------------------------------------------------------
from tantra.portfolio_strategy import (build_portfolio_strategy, EqualWeight,
    TopN, momentum, low_volatility, MonthlyFirstSession, NamedUniverse,
    InverseVolatility, DriftBand)

# --- screener ----------------------------------------------------------------
from tantra.screener import load_catalog, MetricCatalog
```

Verified runnable scripts in `tantra-examples/examples/`:
- Core: `01_loading_data.py`, `02_indicators.py`, `03_order_lifecycle.py`, `06_multi_symbol_portfolio.py`, `07_turtle_breakout_backtest.py`, `08_nifty_options_microstructure.py`, `09_alpha30_factor_model.py`, `10_walkforward_optimization.py`, `12_portfolio_allocation.py`, `13_black_scholes_greeks.py`, `14_timeseries_forecast.py`, `15_fama_macbeth_factor_regression.py`
- Backtesting & Optimizer: `backtesting/01_first_backtest.py`, `02_cost_modeling.py`, `03_latency_modeling.py`, `04_walk_forward.py`, `05_monte_carlo.py`, `optimizer/03_deflated_sharpe_analysis.py`
- Strategies & StockSharp: `strategies/02_with_indicators.py`, `04_risk_management.py`, `07_declarative_long_short.py`, `16_dynamic_position_sizing.py`, `17_sector_rotation.py`, `stocksharp/01_pairs_trading.py`, `05_risk_parity.py`
- Screening & Funds: `screening/01_multibagger_screener.py`, `03_dividend_yield_screener.py`, `04_intelligent_investor_screener.py`, `05_net_net_screener.py`, `09_sector_relative_value.py`, `11_qvm_buckets.py`, `mutual_funds/01_fetch_nav.py`, `02_sip_backtest.py`, `04_portfolio_optimization.py`, `storage/03_import_amfi_nav.py`
- Options & Basic: `options/01_option_chain.py`, `02_greeks_calculation.py`, `03_backtest_straddle.py`, `04_backtest_iron_condor.py`, `basic/06_paper_trading.py`
