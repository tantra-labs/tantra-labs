# Tantra Platform & Exact-Decimal Lab Setup

Reading about markets without computing on data is like reading about swimming
from a couch. Every chapter in this book ends with a **Tantra Verification Lab**
that runs **100% offline, deterministically, and in exact `Decimal` arithmetic**
on the Tantra platform.

## 1. Why "Zero Floats" Is a First-Principles Rule

In Feynman fashion, let's test binary floating-point numbers before trusting
them with money. Open Python and compute `0.1 + 0.2`:

```python
from decimal import Decimal

print("float:  ", 0.1 + 0.2)                          # 0.30000000000000004
print("Decimal:", Decimal("0.1") + Decimal("0.2"))    # 0.3
```

Computers store `float` in base-2 (binary). Just as `1/3` never terminates in
base-10 (`0.3333...`), `1/10` (`₹0.10`, ten paise!) never terminates in base-2.
Multiply that tiny error across 10,000 fills, daily bond coupon accruals, or
mark-to-market margin calls, and your ledger drifts out of reconciliation.

**Tantra's binding rule (and yours throughout this book):**
- Every price, quantity, fee, coupon, yield, margin, return, and P&L value is
  constructed as `Decimal("...")` from a **string** (never `Decimal(0.1)`, which
  inherits the float error first!).
- Only pure mathematical transcendental approximations (like `math.exp` or
  `math.log` when computing a continuous discount factor or standard-normal CDF)
  may momentarily touch a float — and their result is immediately converted back
  to `Decimal(str(...))` or computed via Decimal's built-in `.ln()`, `.exp()`,
  and `.sqrt()` methods!

Good news: Python's `decimal.Decimal` natively supports `.sqrt()`, `.ln()`, and
`.exp()`! You almost never need `math` floats at all.

```python
from decimal import Decimal

x = Decimal("2")
print("sqrt(2):", x.sqrt())
print("ln(2):  ", x.ln())
print("exp(1): ", Decimal("1").exp())
```

## 2. Setting Up Your Workspace

From the `tantra-labs` workspace root:

```bash
# 1. Activate the workspace Python virtual environment
source .venv/bin/activate

# 2. Verify Python and the Tantra wheel are importable
python3 -c "import tantra, tantra_examples; print('Tantra ready!')"

# 3. Run your first deterministic data loader
python3 tantra-examples/examples/01_loading_data.py
```

If you are working on a fresh clone and need to rebuild the Rust/PyO3 wheel:

```bash
# Always use the canonical prod profile in tantra-labs
cd tantra-ffi
maturin develop --profile prod
```

## 3. Core Tantra Surfaces Used in This Book

You do not need to memorize this list now — return here whenever a lab imports a
helper:

| Module | What it gives you | Used in |
|---|---|---|
| `tantra_examples` | `SampleInstruments`, `synthetic_bars(...)`, `trending_bars(...)` — deterministic OHLCV bars in `Decimal` | Parts I–VII |
| `tantra.indicators` | `SMA`, `EMA`, `RSI`, `Macd`, `Bollinger`, `Atr`, `Ichimoku`, `Adx`, `Donchian` | Part IV, VI |
| `tantra.quant` | `returns`, `mean`, `std_dev`, `covariance_matrix`, `ols`, `solve_linear_system` | Parts II, V, VI |
| `tantra.options` | `bs_price`, `bs_greeks`, `implied_volatility`, `OptionChain`, `OptionContract` | Part VII |
| `tantra.paper` | `PaperSession` — realistic offline order/fill/position/equity simulator | Parts I, IV, VI |
| `tantra` | `Strategy`, `Parameter`, `run` — deterministic strategy backtest engine | Parts IV, V, VI |
| `tantra.portfolio_strategy` | `build_portfolio_strategy`, `EqualWeight`, `TopN`, `momentum`, `low_volatility`, `InverseVolatility`, `DriftBand` | Parts V, VI, VIII |
| `tantra.screener` | `load_catalog`, `MetricCatalog` — systematic fundamental & factor screening | Parts III, V, VI |

## 4. Your Personal Lab & Journal Folder

Create a clean working folder outside the git repo (or in a scratch folder) for
your labs and Feynman Notebooks:

```
my-tantra-study/
├── feynman-notebook/     # Blank-page teach-backs (one file per chapter)
├── labs/                 # Your modified lab scripts (p1_01.py, p2_03.py, ...)
├── macro-dashboard/      # Monthly GDP, CPI, PMI, G-sec yield & USD/INR tracker
└── trade-journal/        # Paper-trading & long-short portfolio attribution log
```

## 5. Quick Smoke Test (Run Before Chapter 1.1)

```python
from decimal import Decimal
from tantra.quant import returns, mean, std_dev
from tantra_examples import SampleInstruments, synthetic_bars

bars = synthetic_bars(
    SampleInstruments.NIFTY50,
    days=60,
    seed=42,
    base_price_paise=24_000,
)
closes = [b.close for b in bars]
rets = returns(closes)

print("Bars loaded: ", len(bars))
print("First close: ", closes[0], type(closes[0]).__name__)
print("Mean return: ", mean(rets))
print("Daily vol:   ", std_dev(rets))
```

Expected output: `Bars loaded: 60`, `First close` printed as a `Decimal`, plus
exact `Decimal` mean daily return and daily volatility. Because `seed=42` is
fixed, your numbers will be identical every time you run the script — which
means every bug you fix is verifiable, not a lucky random draw.

**Next:** [1.1 — Money, Compounding, Logs & Exact Decimal Math](../p1-foundations/01-math-compounding.md)
