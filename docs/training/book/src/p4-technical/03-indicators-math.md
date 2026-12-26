# 4.3 — The Mathematics Behind Technical Indicators & System Design

> **Part IV:** Technical Analysis & Execution Mechanics (CFTe I/II Core)  
> **Focus:** First-principles mathematical derivation of SMA, EMA, Wilder's RSI, MACD, Bollinger Bands, True Range/ATR, ADX/DMI, Donchian Channels, Ichimoku Cloud, Fibonacci ratios, and disciplined system architecture  
> **PLO:** Never treat an indicator as a colored-line black box—derive every formula by hand in `Decimal`, diagnose its lag and regime failure modes, and assemble clean, warm-up-safe trading systems  
> **Prerequisites:** [4.2 — Chart Patterns, Gaps, Volume, Sentiment & Market Cycles](02-patterns-gaps-volume-cycles.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Derive **SMA** and **EMA** (`alpha = 2 / (N + 1)`) from first principles and quantify the exact trade-off between **smoothing lag** and **whipsaw responsiveness**.
2. Compute **Wilder's RSI(14)** step-by-step, apply **Constance Brown's range-shift rules** (bull `40–80` vs. bear `20–60`), and distinguish regular vs. hidden divergences.
3. Derive **MACD** (`EMA(12) - EMA(26)`, `Signal = EMA(9)`, `Histogram`) and interpret the Histogram as the **discrete second derivative** (momentum acceleration).
4. Compute **Bollinger Bands** (`SMA(20) ± k·sigma`), **True Range**, and **ATR(14)**, and use ATR for **volatility-normalized stops and position sizing**.
5. Derive **ADX/DMI** (trend *strength* vs. direction), **Donchian Channels**, **Ichimoku Cloud**, and **Fibonacci retracements/extensions**, and organize them into a modular trading system with strict warm-up `None` hygiene and anti-curve-fitting guardrails.

---

## 1. Moving Averages: SMA vs. EMA (Lag vs. Responsiveness)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you want to know whether your daily running speed is improving, even though some days are windy and some days you feel tired.
- A **Simple Moving Average (SMA)** averages your last `N` days with **equal weight**. Yesterday's run and the run from 20 days ago get the exact same vote. The weird side effect? A huge jump 21 days ago suddenly *drops out of the window* today—making the average jerk even if today was completely boring ("the drop-off effect").
- An **Exponential Moving Average (EMA)** is like human memory: **today gets the loudest vote**, yesterday gets a little less, and older days fade smoothly away without ever abruptly dropping off a cliff.

Crossovers (**Golden Cross**: `SMA(50)` crossing above `SMA(200)`; **Death Cross**: `SMA(50)` crossing below `SMA(200)`) are simply slow-motion votes confirming that recent average prices have overtaken long-term average prices.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Simple Moving Average (period N):
  SMA_t(N) = (P_t + P_{t-1} + ... + P_{t-N+1}) / N
  Average lag ≈ (N - 1) / 2 bars

Exponential Moving Average (period N):
  alpha    = 2 / (N + 1)
  EMA_N    = SMA_N(N)                              (seed on bar N)
  EMA_t    = alpha * P_t + (1 - alpha) * EMA_{t-1} (for t > N)
```

Worked hand calculation (`N = 5`, prices `[100, 102, 104, 103, 106, 111]`):
- Bar 5: `SMA(5) = (100 + 102 + 104 + 103 + 106) / 5 = 515 / 5 = 103.00`. Seed `EMA_5 = 103.00`.
- Bar 6 (`P_6 = 111`):
  - `SMA_6 = (102 + 104 + 103 + 106 + 111) / 5 = 526 / 5 = 105.20`.
  - `alpha = 2 / (5 + 1) = 1/3`.
  - `EMA_6 = (1/3) * 111 + (2/3) * 103 = 37 + 68.6667 = 105.67` (reacts faster to the jump!).

```python
from decimal import Decimal, ROUND_HALF_UP

prices = [Decimal("100"), Decimal("102"), Decimal("104"), Decimal("103"), Decimal("106"), Decimal("111")]
n = 5
q = Decimal("0.01")

sma_5 = sum(prices[:n]) / Decimal(n)
sma_6 = sum(prices[1 : n + 1]) / Decimal(n)

alpha = Decimal("2") / Decimal(n + 1)
ema_5 = sma_5
ema_6 = alpha * prices[5] + (Decimal("1") - alpha) * ema_5

print(f"Bar 5 -> SMA(5): {sma_5.quantize(q, ROUND_HALF_UP)} | EMA(5): {ema_5.quantize(q, ROUND_HALF_UP)}")
print(f"Bar 6 -> SMA(5): {sma_6.quantize(q, ROUND_HALF_UP)} | EMA(5): {ema_6.quantize(q, ROUND_HALF_UP)}")
```

**Output:**

```text
Bar 5 -> SMA(5): 103.00 | EMA(5): 103.00
Bar 6 -> SMA(5): 105.20 | EMA(5): 105.67
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "The Golden Cross predicts a bull market."** By the time `SMA(50)` crosses above `SMA(200)`, a stock has typically already rallied 15%–30% off its lows. Moving average crossovers are **trend-following filters**, not bottom-calling oracles—and in sideways ranges they bleed death-by-a-thousand-whipsaws.
- **Myth 2: "Shorter EMA = better because less lag."** You cannot beat the signal-processing uncertainty principle: cutting lag lets high-frequency market noise flood straight into your signals.

---

## 2. Momentum Oscillators: Wilder's RSI & MACD

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine watching a sprinter run up a hill:
- **RSI (Relative Strength Index)** asks: *"Over the last 14 strides, what fraction of the sprinter's total effort went UPWARD versus DOWNWARD?"* It squeezes that ratio into a `0` to `100` speedometer.
- **MACD (Moving Average Convergence Divergence)** compares a fast average (`EMA(12)`) against a slow average (`EMA(26)`).
  - The **MACD Line** (`Fast - Slow`) is like **velocity**: how quickly price is pulling away from its baseline.
  - The **Signal Line** (`EMA(9)` of MACD) is the smoothed velocity.
  - The **Histogram** (`MACD - Signal`) is **acceleration** (the second derivative): even while price is still climbing, a shrinking positive histogram warns that the engine is running out of thrust *before* price actually turns down!

Now here is the million-rupee insight from **Constance Brown** (CMT classic *Technical Analysis for the Trading Professional*): retail textbooks tell you `RSI > 70 = sell (overbought)` and `RSI < 30 = buy (oversold)`. **That is catastrophically wrong in trending markets!**
- In a **Bull Market**, RSI shifts upward into the **40–80 zone**: pullbacks find support at **40–50** (not 30!), and RSI routinely lives above 70 during the strongest part of the rally.
- In a **Bear Market**, RSI shifts downward into the **20–60 zone**: bounces die at **55–65** (not 70!), and buying RSI < 30 means catching falling knives all the way down.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Wilder's RSI (standard N = 14):
  Change_t   = Close_t - Close_{t-1}
  Gain_t     = max(Change_t, 0)
  Loss_t     = max(-Change_t, 0)

  Initial (bar N):
    AvgGain_N = sum(Gain_1..N) / N
    AvgLoss_N = sum(Loss_1..N) / N

  Wilder Smoothing (bar t > N; equivalent to EMA with alpha = 1 / N):
    AvgGain_t = (AvgGain_{t-1} * (N - 1) + Gain_t) / N
    AvgLoss_t = (AvgLoss_{t-1} * (N - 1) + Loss_t) / N

  RS_t  = AvgGain_t / AvgLoss_t
  RSI_t = 100 - (100 / (1 + RS_t))    (if AvgLoss_t == 0, RSI_t = 100)

MACD (12, 26, 9):
  MACD_t      = EMA_t(12) - EMA_t(26)
  Signal_t    = EMA_t(9) of MACD
  Histogram_t = MACD_t - Signal_t
```

Exact hand-verifiable `N = 4` Wilder RSI example (`Closes = [100, 104, 102, 108, 110, 107]`):
- Changes: `[+4, -2, +6, +2, -3]` -> Gains: `[4, 0, 6, 2, 0]`, Losses: `[0, 2, 0, 0, 3]`.
- Bar 4 seed: `AvgGain = (4+0+6+2)/4 = 3.00`, `AvgLoss = (0+2+0+0)/4 = 0.50` -> `RS = 6.00` -> `RSI = 100 - 100/7 = 85.71`.
- Bar 5 (`Change = -3`):
  - `AvgGain = (3.00 * 3 + 0) / 4 = 2.25`
  - `AvgLoss = (0.50 * 3 + 3) / 4 = 1.125`
  - `RS = 2.25 / 1.125 = 2.00` -> `RSI = 100 - 100/3 = 66.67`.

MACD acceleration check:
- Day 1: `EMA(12) = 2540`, `EMA(26) = 2512` -> `MACD = +28.00`, `Signal = +21.50` -> `Hist = +6.50`.
- Day 2: `EMA(12) = 2545`, `EMA(26) = 2519` -> `MACD = +26.00`, `Signal = 0.2*(26.00) + 0.8*(21.50) = +22.40` -> `Hist = +3.60` (momentum decelerating despite positive MACD!).

```python
from decimal import Decimal, ROUND_HALF_UP


def wilder_rsi_series(closes: list[Decimal], period: int) -> list[Decimal | None]:
    q = Decimal("0.01")
    out: list[Decimal | None] = [None] * len(closes)
    gains: list[Decimal] = []
    losses: list[Decimal] = []

    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(diff if diff > 0 else Decimal("0"))
        losses.append(-diff if diff < 0 else Decimal("0"))

    avg_gain = sum(gains[:period]) / Decimal(period)
    avg_loss = sum(losses[:period]) / Decimal(period)

    def calc_rsi(ag: Decimal, al: Decimal) -> Decimal:
        if al == Decimal("0"):
            return Decimal("100.00")
        rs = ag / al
        return (Decimal("100") - (Decimal("100") / (Decimal("1") + rs))).quantize(q, ROUND_HALF_UP)

    out[period] = calc_rsi(avg_gain, avg_loss)
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * Decimal(period - 1) + gains[i]) / Decimal(period)
        avg_loss = (avg_loss * Decimal(period - 1) + losses[i]) / Decimal(period)
        out[i + 1] = calc_rsi(avg_gain, avg_loss)
    return out


closes = [Decimal("100"), Decimal("104"), Decimal("102"), Decimal("108"), Decimal("110"), Decimal("107")]
print("Wilder RSI(4):", wilder_rsi_series(closes, period=4))

# MACD Histogram deceleration check
macd_d1, sig_d1 = Decimal("28.00"), Decimal("21.50")
macd_d2 = Decimal("26.00")
sig_d2 = (Decimal("0.2") * macd_d2 + Decimal("0.8") * sig_d1).quantize(Decimal("0.01"), ROUND_HALF_UP)
print(f"MACD Hist Day 1: {macd_d1 - sig_d1} -> Day 2: {macd_d2 - sig_d2}")
```

**Output:**

```text
Wilder RSI(4): [None, None, None, None, Decimal('85.71'), Decimal('66.67')]
MACD Hist Day 1: 6.50 -> Day 2: 3.60
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "RSI < 30 is always a bargain."** In a bear market (e.g., an earnings collapse or credit crunch), RSI can stay pinned between `15` and `35` for weeks while a stock loses 50%. Use Constance Brown's range-shift rule: buy RSI dips to `40–50` *in uptrends*; short RSI bounces to `55–65` *in downtrends*.
- **Myth 2: "Regular divergence means immediate reversal."** Regular bearish divergence (price makes a Higher High, RSI makes a Lower High) shows *slowing momentum*, not an automatic top—a strong trend can print triple divergences before breaking. Also know **Hidden Divergence** (in an uptrend: price prints a Higher Low while RSI prints a Lower Low)—a high-probability *trend-continuation* signal!
- **Edge Case — Absolute MACD Cannot Compare Two Stocks:** A ₹25,000 stock has MACD swings of `±400`, while a ₹100 stock has MACD swings of `±1.5`. Never set universal fixed MACD thresholds across stocks; normalize by price (PPO) or ATR if screening cross-sectionally.

---

## 3. Volatility Engines: Bollinger Bands & True Range / ATR

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine walking a dog on a retractable leash down the middle of a park trail:
- **Bollinger Bands** measure the trail width using recent statistical wobble (**standard deviation**). When the dog is sleepy (quiet, tight consolidation), the leash shrinks tightly—that is a **Bollinger Squeeze**, telling you volatility is compressed like a coiled spring and a sharp directional expansion is coming soon (though it does *not* tell you which direction!). When the dog sprints (volatility explosion), the bands flare wide apart.
- **True Range (TR) & Average True Range (ATR)** solve a blind spot in simple daily ranges (`High - Low`). Suppose a stock closed yesterday at `₹500`, gapped up overnight on earnings to open at `₹520`, and drifted gently between `₹518` and `₹532`. `High - Low` says *"only ₹14 of movement!"*—completely ignoring the `₹20` overnight jump! J. Welles Wilder's **True Range** stretches from yesterday's close to today's extreme (`₹532 - ₹500 = ₹32`) so overnight gaps are never hidden.

**ATR(14)** is the most valuable risk-management indicator in trading: instead of arbitrary "2% stops" that get whipsawed on volatile mid-caps and are too wide on sleepy utilities, you place stops at `2 × ATR` and scale your share count inversely to ATR so every position carries **identical rupee risk**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Bollinger Bands (standard N = 20, k = 2):
  Middle = SMA(N)
  sigma  = sqrt( (1 / N) * sum_{i=1..N} (P_i - Middle)^2 )   (population std dev)
  Upper  = Middle + k * sigma
  Lower  = Middle - k * sigma
  Bandwidth = (Upper - Lower) / Middle

True Range & ATR (standard N = 14):
  TR_t  = max( High_t - Low_t,  |High_t - Close_{t-1}|,  |Low_t - Close_{t-1}| )
  ATR_t = Wilder_Smooth(TR, N)

ATR Volatility-Normalized Position Sizing:
  Risk_Budget   = Account_Equity * Risk_Fraction
  Stop_Distance = Stop_Mult * ATR
  Shares        = floor( Risk_Budget / Stop_Distance )
```

Worked calculations:
1. **Bollinger Bands** on 5 closes `[100, 102, 104, 106, 108]` (`k = 2`):
   - `Middle = 104.00`. Deviations: `[-4, -2, 0, +2, +4]`. Sum of squares `= 16 + 4 + 0 + 4 + 16 = 40`.
   - Variance `= 40 / 5 = 8`. `sigma = sqrt(8) = 2.8284`.
   - `Upper = 104 + 5.6569 = 109.66`, `Lower = 104 - 5.6569 = 98.34`.
2. **True Range & ATR Sizing:**
   - `Prev_Close = ₹500`, `H = ₹532`, `L = ₹518` -> `TR = max(14, 32, 18) = ₹32`.
   - Equity `= ₹10,00,000`, Risk `= 1%` (`₹10,000`), `ATR(14) = ₹25`, Stop `= 2 × ATR = ₹50` -> `Shares = floor(10,000 / 50) = 200 shares`.

```python
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

q = Decimal("0.01")

# 1. Exact Bollinger Bands (N=5, k=2)
window = [Decimal("100"), Decimal("102"), Decimal("104"), Decimal("106"), Decimal("108")]
mid = sum(window) / Decimal(len(window))
variance = sum((x - mid) ** 2 for x in window) / Decimal(len(window))
sigma = variance.sqrt()
upper = (mid + Decimal("2") * sigma).quantize(q, ROUND_HALF_UP)
lower = (mid - Decimal("2") * sigma).quantize(q, ROUND_HALF_UP)
print(f"Bollinger -> Lower: {lower} | Mid: {mid:.2f} | Upper: {upper} | Sigma: {sigma:.4f}")

# 2. Exact True Range & ATR Position Sizing
prev_c, high, low = Decimal("500"), Decimal("532"), Decimal("518")
tr = max(high - low, abs(high - prev_c), abs(low - prev_c))

equity = Decimal("1000000")
risk_pct = Decimal("0.01")
atr14 = Decimal("25")
stop_dist = Decimal("2") * atr14
shares = ((equity * risk_pct) / stop_dist).to_integral_value(rounding=ROUND_FLOOR)
print(f"True Range: ₹{tr} | Stop (2*ATR): ₹{stop_dist} | Position Size: {shares} shares")
```

**Output:**

```text
Bollinger -> Lower: 98.34 | Mid: 104.00 | Upper: 109.66 | Sigma: 2.8284
True Range: ₹32 | Stop (2*ATR): ₹50 | Position Size: 200 shares
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "Price touched the Upper Bollinger Band, so sell!"** John Bollinger himself explicitly warned against this! In a strong breakout, price **"walks the band"**—hugging the Upper Band for weeks while mean-reversion shorts get crushed. A band touch is *normal volatility*, never an automatic reversal signal.
- **Myth 2: "2-sigma Bollinger Bands contain 95% of all prices."** Only if returns were independent and Normally distributed! Real asset prices trend and exhibit fat tails—empirically, roughly 85%–88% of bars sit inside 2-sigma bands, and the 12%–15% outside is where the biggest trend moves live.
- **Myth 3: "ATR tells you trend direction."** ATR is strictly non-negative and direction-blind: a stock crashing 5% every day has a huge rising ATR, identical to one rocketing 5% every day.

---

## 4. Trend-Strength & Breakout Frameworks: ADX/DMI, Donchian, Ichimoku & Fibonacci

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine driving across India with four different dashboard gauges:
- **ADX / DMI (Average Directional Index):** Two directional lines (`+DI` for buyers, `-DI` for sellers) tell you *which way* the wind is blowing, while **ADX** tells you *how hard* it is blowing (`< 20` = choppy swamp, use mean reversion; `> 25` = strong highway trend, use trend following). **Crucial rule:** ADX rises in *both* strong uptrends and strong crashes!
- **Donchian Channels (Turtle Trading):** The simplest breakout engine ever built—draw a ceiling at the highest high of the last 20 days and a floor at the lowest low. If price punches through the 20-day ceiling, buy; exit if it breaks the 10-day floor. Zero opinions, zero forecasting—pure mechanical trend capture.
- **Ichimoku Kinko Hyo ("One-Glance Equilibrium Chart"):** A complete Japanese all-in-one dashboard:
  - **Tenkan-sen (9)** = fast midpoint; **Kijun-sen (26)** = medium equilibrium baseline.
  - **Kumo (Cloud)** = shaded zone between **Senkou Span A** and **Senkou Span B**, projected **26 bars into the future** as dynamic S/R. Above cloud = bullish regime; inside cloud = noisy transition; below cloud = bearish regime.
  - **Chikou Span** = today's close shifted 26 bars backward to check clear air against past price action.
- **Fibonacci Retracements & Extensions (`38.2%`, `50.0%`, `61.8%`, `161.8%`):** Ratios derived from the Golden Ratio (`phi = 1.618`, `1/phi = 0.618`, `1/phi^2 = 0.382`). They work not because markets obey mystical geometry, but as **self-fulfilling liquidity landmarks** where institutional algorithms and swing traders cluster limit orders when aligned with horizontal S/R.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
ADX / DMI (Wilder 14):
  +DM = High_t - High_{t-1}  (if positive AND > Low_{t-1} - Low_t, else 0)
  -DM = Low_{t-1} - Low_t    (if positive AND > High_t - High_{t-1}, else 0)
  +DI = 100 * (WilderSmooth(+DM, 14) / ATR(14))
  -DI = 100 * (WilderSmooth(-DM, 14) / ATR(14))
  DX  = 100 * |+DI - -DI| / (+DI + -DI)
  ADX = WilderSmooth(DX, 14)

Donchian Channel (N):
  Upper_t = max(High_{t-N+1..t})
  Lower_t = min(Low_{t-N+1..t})

Ichimoku (9, 26, 52):
  Tenkan    = (HH(9)  + LL(9))  / 2
  Kijun     = (HH(26) + LL(26)) / 2
  Senkou_A  = (Tenkan + Kijun)  / 2     (plotted +26 bars ahead)
  Senkou_B  = (HH(52) + LL(52)) / 2     (plotted +26 bars ahead)

Fibonacci Retracements (Swing Low L -> Swing High H, Range R = H - L):
  38.2% = H - 0.382 * R   |   50.0% = H - 0.500 * R   |   61.8% = H - 0.618 * R
  161.8% Extension = L + 1.618 * R
```

Worked calculations:
- **ADX / DMI:** Smoothed `+DM = 12`, `-DM = 4`, `ATR = 40` -> `+DI = 30.00`, `-DI = 10.00` -> `DX = 100 * |30 - 10| / (30 + 10) = 50.00`.
- **Fibonacci** on Swing Low `₹1,000` -> Swing High `₹1,500` (`R = ₹500`):
  - `38.2% = ₹1,309.00`, `50.0% = ₹1,250.00`, `61.8% = ₹1,191.00`, `161.8% ext = ₹1,809.00`.

```python
from decimal import Decimal, ROUND_HALF_UP

q = Decimal("0.01")

# ADX / DX check
plus_dm, minus_dm, atr = Decimal("12"), Decimal("4"), Decimal("40")
plus_di = (Decimal("100") * plus_dm / atr).quantize(q, ROUND_HALF_UP)
minus_di = (Decimal("100") * minus_dm / atr).quantize(q, ROUND_HALF_UP)
dx = (Decimal("100") * abs(plus_di - minus_di) / (plus_di + minus_di)).quantize(q, ROUND_HALF_UP)
print(f"+DI: {plus_di} | -DI: {minus_di} | DX: {dx}")

# Fibonacci Retracement & Extension levels
low, high = Decimal("1000"), Decimal("1500")
rng = high - low
levels = {
    "38.2% ret": (high - Decimal("0.382") * rng).quantize(q, ROUND_HALF_UP),
    "50.0% ret": (high - Decimal("0.500") * rng).quantize(q, ROUND_HALF_UP),
    "61.8% ret": (high - Decimal("0.618") * rng).quantize(q, ROUND_HALF_UP),
    "161.8% ext": (low + Decimal("1.618") * rng).quantize(q, ROUND_HALF_UP),
}
print("Fibonacci levels:", levels)
```

**Output:**

```text
+DI: 30.00 | -DI: 10.00 | DX: 50.00
Fibonacci levels: {'38.2% ret': Decimal('1309.00'), '50.0% ret': Decimal('1250.00'), '61.8% ret': Decimal('1191.00'), '161.8% ext': Decimal('1809.00')}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "High ADX = bullish."** If `-DI = 42`, `+DI = 11`, and `ADX = 46`, you are looking at a **freight-train downtrend**. Always inspect `+DI` vs. `-DI` for direction and `ADX` strictly for trend *strength*.
- **Myth 2: "Drawing 9 Fibonacci retracements until one fits."** If you draw enough lines (`23.6%`, `38.2%`, `50%`, `61.8%`, `78.6%`, `88.6%`), *some* line will always look like it caught the bounce in hindsight! Only respect a Fibonacci level when it forms **confluence** with an objective prior S/R zone or moving average.
- **Edge Case — Ichimoku Lookahead Confusion:** Because Senkou Span A/B are projected 26 bars ahead and Chikou is shifted 26 bars behind, novice coders accidentally read *future* bars in backtests! Always verify your backtest compares today's price only against the cloud values computed 26 bars *ago* (already known at time `t`).

---

## 5. System Design Intro: Composing Non-Redundant Rules Without Curve-Fitting

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine building a kitchen recipe by throwing in 5 different brands of salt—you didn't add flavor, you just ruined the dish. Novice traders commit **indicator multicollinearity** by stacking RSI + Stochastic + CCI + Williams %R on one chart: all four are momentum oscillators measuring the *exact same math* and shouting "buy" or "sell" together, giving false confidence!

A disciplined trading system separates **four orthogonal jobs**, using at most one clean tool per job:
1. **Regime / Filter:** Is the market trending or ranging? (e.g., `Price > SMA(200)` or `ADX(14) > 25`).
2. **Entry Signal:** What triggers execution? (e.g., `Donchian(20)` breakout or `EMA(12)/EMA(26)` crossover).
3. **Stop & Sizing:** Where am I wrong, and how many shares? (e.g., `2 × ATR(14)` stop + `1%` fixed-fractional risk).
4. **Exit / Target:** How do I harvest gains? (e.g., trailing `Donchian(10)` low or `3R` partial profit).

Two engineering invariants separate production quant systems from toy scripts:
- **Warm-up `None` Hygiene:** An `EMA(26)` or `SMA(200)` is *undefined* until enough bars have arrived. Your strategy MUST explicitly check `if val is None: return`—never fill missing values with `0` (which creates phantom crossovers on bar 1!).
- **Anti-Curve-Fitting:** If you optimize `EMA(11.7)` vs. `EMA(27.3)` and `RSI(13)` on 2 years of Nifty data until the equity curve looks like a straight line, you have memorized past noise (**overfitting**). Real edges survive across neighboring parameter values (e.g., `Donchian(15)` through `Donchian(30)` all stay profitable)—previewing our rigorous walk-forward and out-of-sample testing in Part V.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
System Blueprint (4 Orthogonal Components):
  1. Regime Filter  : ADX(14) >= 20  AND  Close > SMA(50)
  2. Entry Trigger  : Close > Prior_Donchian_Upper(20)
  3. Stop & Sizing  : Stop = Entry - 2 * ATR(14);  Qty = floor(0.01 * Equity / (2 * ATR))
  4. Trailing Exit  : Close < Prior_Donchian_Lower(10)

Warm-up Guard:
  Require ALL indicators != None before evaluating ANY entry condition.
```

```python
from decimal import Decimal, ROUND_FLOOR


def evaluate_system_bar(
    close: Decimal,
    sma50: Decimal | None,
    adx14: Decimal | None,
    donchian20_upper: Decimal | None,
    atr14: Decimal | None,
    equity: Decimal,
) -> dict[str, object]:
    # Strict warm-up hygiene: refuse to act until every indicator is ready
    if None in (sma50, adx14, donchian20_upper, atr14):
        return {"action": "WARMUP_WAIT"}

    assert sma50 is not None and adx14 is not None and donchian20_upper is not None and atr14 is not None
    if adx14 >= Decimal("20") and close > sma50 and close > donchian20_upper and atr14 > Decimal("0"):
        stop_dist = Decimal("2") * atr14
        stop_price = close - stop_dist
        qty = ((equity * Decimal("0.01")) / stop_dist).to_integral_value(rounding=ROUND_FLOOR)
        return {"action": "BUY", "entry": close, "stop": stop_price, "qty": qty}
    return {"action": "HOLD"}


print("During warmup:", evaluate_system_bar(Decimal("2400"), None, Decimal("26"), Decimal("2380"), Decimal("30"), Decimal("1000000")))
print("Post warmup  :", evaluate_system_bar(Decimal("2410"), Decimal("2310"), Decimal("28"), Decimal("2395"), Decimal("25"), Decimal("1000000")))
```

**Output:**

```text
During warmup: {'action': 'WARMUP_WAIT'}
Post warmup  : {'action': 'BUY', 'entry': Decimal('2410'), 'stop': Decimal('2360'), 'qty': Decimal('200')}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "More indicators = higher accuracy."** Adding 7 filters usually cuts sample size from 200 trades down to 9 cherry-picked historical trades, guaranteeing out-of-sample collapse.
- **Myth 2: "Indicator repainting is harmless."** Indicators that revise past bar values after new bars arrive (e.g., centered moving averages, ZigZag pivots) produce dazzling backtests and catastrophic live losses. Every production indicator in `tantra.indicators` is strictly **causal** (depends only on bars `<= t`).

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and explain these four points from scratch:

1. **Wilder vs. Retail RSI:** Why does buying `RSI < 30` work in sideways ranges yet destroy accounts in bear markets, and how do Constance Brown's range-shift zones fix it?
2. **MACD as Calculus:** Explain how the MACD Line represents velocity while the MACD Histogram represents acceleration—and why the histogram peaks *before* price does.
3. **Why True Range Beats High–Low:** Give a concrete overnight-gap scenario where `High - Low` understates true risk by more than half, and show how `ATR` corrects position sizing.
4. **Orthogonal System Design:** Why is `SMA(50) + Donchian(20) + ATR(14)` vastly superior to `RSI(14) + Stochastic(14) + CCI(20)`?

### Indicator Taxonomy & System Architecture Map

```text
                [ Raw OHLCV Bars (Decimal) ]
                             |
      +----------------------+----------------------+----------------------+
      |                      |                      |                      |
      v                      v                      v                      v
[ Trend / Regime ]     [ Momentum ]          [ Volatility ]       [ Channel / Cloud ]
 SMA, EMA, ADX/DMI     Wilder RSI, MACD      Bollinger, ATR       Donchian, Ichimoku
 (Direction & Power)   (Speed & Accel)       (Risk & Squeezes)    (Breakout & S/R)
      |                      |                      |                      |
      +----------------------+----------------------+----------------------+
                             |
                             v
            [ Strict Warm-up Guard (None -> Wait) ]
                             |
                             v
         [ 1 Filter + 1 Trigger + ATR Stop/Size + Exit ]
```

---

## Tantra Verification Lab

### Lab Goal
Feed synthetic trending bars through Tantra's full production indicator suite (`SMA`, `EMA`, `RSI`, `Macd`, `Bollinger`, `Atr`, `Adx`, `Donchian`, `Ichimoku`) to verify warm-up `None` hygiene, crossover helpers, and exact `Decimal` outputs—matching the patterns in `tantra-examples/examples/02_indicators.py` and `tantra-examples/examples/strategies/02_with_indicators.py`.

### Verification Script

```python
from decimal import Decimal
from tantra.indicators import (
    SMA,
    EMA,
    RSI,
    Macd,
    Bollinger,
    Atr,
    Adx,
    Donchian,
    Ichimoku,
)
from tantra_examples import SampleInstruments, trending_bars

inst = SampleInstruments.nifty()
bars = trending_bars(inst, count=90)

sma20 = SMA(20)
ema12 = EMA(12)
ema26 = EMA(26)
rsi14 = RSI(14)

macd = Macd(fast=12, slow=26, signal=9)
bb = Bollinger(period=20, mult=Decimal("2"))
atr = Atr(period=14)
adx = Adx(di_length=14, adx_smoothing=14)
donchian = Donchian(period=20)
ichimoku = Ichimoku(tenkan=9, kijun=26, senkou_b=52, displacement=26)

cross_ups = 0
ready_bars = 0

for bar in bars:
    h = Decimal(str(bar.high))
    l = Decimal(str(bar.low))
    c = Decimal(str(bar.close))

    s_val = sma20.add(c)
    e12 = ema12.add(c)
    e26 = ema26.add(c)
    r_val = rsi14.add(c)

    if ema12.crosses_above(ema26):
        cross_ups += 1

    m_val = macd.update(c)
    b_val = bb.update(c)
    a_val = atr.update(h, l, c)
    x_val = adx.update(h, l, c)
    d_val = donchian.update(h, l)
    i_val = ichimoku.update(h, l)

    if all(v is not None for v in (s_val, e12, e26, r_val, m_val, b_val, a_val, x_val, d_val, i_val)):
        ready_bars += 1

print(f"Instrument       : {inst} | Bars: {len(bars)}")
print(f"All-ready bars   : {ready_bars} (warm-up safely skipped on early bars)")
print(f"EMA12>EMA26 xing : {cross_ups}")
print(f"Final SMA(20)    : {sma20.value()}")
print(f"Final RSI(14)    : {rsi14.value()}")
print(f"Final MACD       : {macd.update(Decimal(str(bars[-1].close)))}")
print(f"Final Bollinger  : {bb.update(Decimal(str(bars[-1].close)))}")
print(f"Final ATR(14)    : {atr.update(Decimal(str(bars[-1].high)), Decimal(str(bars[-1].low)), Decimal(str(bars[-1].close)))}")
```

### Expected Output
- Every indicator returns `None` during its respective warm-up window (longest warm-up is `Ichimoku` with `senkou_b=52`), so `All-ready bars` equals `39` (`90 - 52 + 1`)—confirming strict `None` hygiene.
- All outputs print exact `Decimal` representations with zero floating-point drift.
- Compare with `tantra-examples/examples/strategies/02_with_indicators.py` and `tantra-examples/examples/strategies/04_risk_management.py`.

### Perturbation Challenge
Write a tiny standalone `Decimal` check comparing your hand-coded `wilder_rsi_series` from Section 2 against `tantra.indicators.RSI(14).add(c)` across all 90 bars and assert that the maximum absolute difference after bar 14 is `<= Decimal("0.01")`.

### Hand-in Checklist
- [ ] All 9 verified `tantra.indicators` classes instantiated with exact documented parameter names.
- [ ] Zero `float` literals passed to any indicator (e.g., `mult=Decimal("2")`).
- [ ] Reviewed `tantra-examples/examples/02_indicators.py` and `strategies/02_with_indicators.py`.

---

## Practice Problems

1. **SMA vs. EMA Response:** Given `N = 9`, compute the EMA smoothing factor `alpha`. If yesterday's `EMA(9)` was `₹400.00` and today closes at `₹425.00`, compute today's `EMA(9)` exactly.
2. **Wilder RSI Step:** On bar 14, `AvgGain = ₹6.00` and `AvgLoss = ₹3.00`. Compute `RSI_14`. On bar 15, the stock drops `₹14.00` (`Gain = 0`, `Loss = 14`). Compute the updated `AvgGain_15`, `AvgLoss_15`, and `RSI_15`.
3. **True Range Under a Gap Down:** Yesterday's close was `₹1,200`. Today the stock gaps down to open at `₹1,140`, trades a High of `₹1,152`, and a Low of `₹1,128`. Compute `High - Low` vs. Wilder's `True Range`.
4. **ATR Volatility Sizing:** Your trading account has `₹8,00,000` equity and a strict `1.5%` risk cap per trade. Stock A has `ATR(14) = ₹15`; Stock B has `ATR(14) = ₹60`. Using a `2 × ATR` stop-loss, how many shares of Stock A vs. Stock B should you buy?
5. **ADX Regime Diagnosis:** A trader sees `ADX(14) = 38`, `+DI = 12`, `-DI = 34`. Should they look for long mean-reversion buys, long trend breakouts, or short trend setups? Explain.
6. **Fibonacci Confluence:** A stock rallies from `₹2,000` to `₹2,800`. Compute the `38.2%`, `50.0%`, and `61.8%` retracement levels and the `161.8%` extension level.

### Solutions

1. `alpha = 2 / (9 + 1) = 0.20`. `EMA_today = 0.20 * 425 + 0.80 * 400 = 85 + 320 = ₹405.00`.
2. Bar 14: `RS = 6 / 3 = 2.00` -> `RSI_14 = 100 - 100 / 3 = 66.67`. Bar 15: `AvgGain = (6 * 13 + 0) / 14 = 78 / 14 = 5.5714`; `AvgLoss = (3 * 13 + 14) / 14 = 53 / 14 = 3.7857`; `RS = 78 / 53 = 1.4717` -> `RSI_15 = 100 - 100 / 2.4717 = 59.54`.
3. `High - Low = 1,152 - 1,128 = ₹24`. `|H - PrevC| = 48`; `|L - PrevC| = |1,128 - 1,200| = ₹72`. `True Range = max(24, 48, 72) = ₹72` (3× the intraday range!).
4. Risk budget `= 8,00,000 * 0.015 = ₹12,000`. Stock A stop `= 2 * 15 = ₹30` -> `floor(12,000 / 30) = 400 shares`. Stock B stop `= 2 * 60 = ₹120` -> `floor(12,000 / 120) = 100 shares`. Both risk exactly `₹12,000`!
5. **Short trend setups.** `ADX = 38` confirms a strong trend, and `-DI (34) > +DI (12)` confirms sellers are firmly in control.
6. Range `= 800`. `38.2% = 2,800 - 305.60 = ₹2,494.40`; `50.0% = ₹2,400.00`; `61.8% = 2,800 - 494.40 = ₹2,305.60`; `161.8% ext = 2,000 + 1,294.40 = ₹3,294.40`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. What is the EMA smoothing factor `alpha` for period `N = 19`? | 0.05 | 0.10 | 0.19 | 0.20 | **B** |
| 2. According to Constance Brown, where does RSI typically find *support* during a bull market? | 10–20 | 20–30 | 40–50 | 70–80 | **C** |
| 3. In MACD, what does a positive yet shrinking Histogram indicate? | Price is negative | Uptrend momentum is decelerating | Volatility is zero | EMA(12) is below EMA(26) | **B** |
| 4. Why does Wilder's True Range inspect `Prev_Close` in addition to `High - Low`? | To compute dividends | To capture overnight gap volatility | To smooth volume | To eliminate uptrends | **B** |
| 5. What does an `ADX(14)` reading of `42` tell you by itself? | Strong uptrend | Strong downtrend | Strong trend (direction must be read from `+DI` vs `-DI`) | Sideways chop | **C** |
| 6. In Ichimoku Cloud, which two lines form the shaded Kumo cloud? | Tenkan & Kijun | Senkou Span A & Senkou Span B | Chikou & Tenkan | EMA(12) & EMA(26) | **B** |
| 7. Combining RSI, Stochastic, and CCI in one system is an example of: | Orthogonal diversification | Indicator multicollinearity (redundant signals) | Volatility normalization | Walk-forward testing | **B** |
| 8. What must a trading strategy do when an indicator returns `None` during warm-up? | Replace `None` with `0` | Skip signal evaluation and wait until all indicators are ready | Force a market buy | Disable stop-losses | **B** |

---

## Glossary

- **ADX (Average Directional Index):** A 0–100 Wilder indicator measuring trend *strength* (not direction) derived from smoothed `DX`.
- **ATR (Average True Range):** Wilder-smoothed average of True Range, used to normalize stops and position sizes across different volatility regimes.
- **Bollinger Squeeze:** A period of unusually narrow Bollinger Bandwidth signaling volatility compression prior to an expansion move.
- **Constance Brown Range-Shift:** The empirical rule that RSI oscillates in `40–80` during bull regimes and `20–60` during bear regimes.
- **Donchian Channel:** Highest high and lowest low over the last `N` bars, forming the core of classic Turtle breakout systems.
- **EMA (Exponential Moving Average):** A recursively weighted moving average (`alpha = 2 / (N + 1)`) giving highest weight to the most recent price.
- **Ichimoku Cloud (Kumo):** The future-projected zone between Senkou Span A and Senkou Span B acting as dynamic regime filter and support/resistance.
- **Indicator Multicollinearity:** Stacking multiple indicators from the same mathematical family (e.g., three oscillators), creating false confirmation without adding new information.
- **MACD Histogram:** `MACD Line - Signal Line`, representing the rate of change (acceleration) of trend momentum.
- **True Range (TR):** `max(H - L, |H - PrevC|, |L - PrevC|)`, capturing both intraday range and overnight gap jumps.

---

**Next:** [4.4 — Elliott Wave, Crowd Psychology, Terminal Ops & Paper Trading](04-elliott-psychology-terminal.md)
