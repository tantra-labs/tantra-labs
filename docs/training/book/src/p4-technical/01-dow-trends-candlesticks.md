# 4.1 — Dow Theory, Market Structure, Trends, S/R & Candlesticks

> **Part IV:** Technical Analysis & Execution Mechanics (CFTe I/II Core)  
> **Focus:** Price as the footprint of crowd positioning, Dow Theory, market structure, support/resistance zones, and Japanese candlesticks in context  
> **PLO:** Read raw price action structurally before touching any indicator, distinguish genuine trend shifts from noise, and use technicals for disciplined entry/exit *timing* after macro and fundamental *direction*  
> **Prerequisites:** [2.4 — Cross-Asset Intermarket Transmission & The Four Macro Regimes](../p2-macro/04-cross-asset-regimes.md) and [3.4 — Valuation Methods & 3-Statement Modeling](../p3-fundamentals/04-valuation-modeling.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Articulate why technical analysis measures **positioning and liquidity** rather than "predicting the future," and how institutional desks (ITPM style) combine macro/fundamental direction with technical timing.
2. Construct and interpret Line, OHLC Bar, Candlestick, Renko, Kagi, and Point & Figure charts, and explain mathematically why **logarithmic price scales** prevent visual distortion over multi-year horizons.
3. Apply all **six tenets of Dow Theory**—primary/secondary/minor trends, the three market phases, index confirmation, and volume confirmation—while accounting for its built-in lag.
4. Map **Market Structure** using Higher Highs/Higher Lows (HH/HL), Lower Highs/Lower Lows (LH/LL), Break of Structure (BoS), trendlines, channels, and **Support/Resistance (S/R) zones** with role reversal.
5. Quantify single-bar and multi-bar **Japanese Candlestick patterns** (Doji, Hammer, Shooting Star, Marubozu, Engulfing, Harami, Morning/Evening Star) strictly in `Decimal` terms and evaluate them only with trend context and volume.

---

## 1. Philosophy of Technical Analysis & Chart Construction

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine watching a crowded street market where mango prices change every ten minutes. A **fundamental analyst** visits the mango farms, checks rainfall, counts trucks on the highway, and calculates that mangoes *ought* to cost ₹120/kg. A **technical analyst** stands in the market square with a stopwatch and watches *how fast buyers are grabbing crates, at what price sellers suddenly flood the stalls, and where buyers refuse to step in*.

Neither person has a magic crystal ball. The fundamental analyst tells you **which way the river flows** (the macro and valuation tide over months). The technical analyst tells you **when to step into the boat** (timing, liquidity, and where other traders have placed their stops). Institutional portfolio managers—following the ITPM discipline—never pit the two against each other: macro and fundamentals choose *what* to own or short; technicals choose *when* to enter, where you are **wrong** (invalidation), and how to size the risk.

And how do you draw the map of those mango trades?
- **Line chart:** connects only closing prices—clean for big-picture trend, hides intraday panic.
- **OHLC Bar & Candlestick charts:** plot four numbers per period (**Open, High, Low, Close**)—showing who won the tug-of-war between buyers and sellers.
- **Price-only charts (Renko, Kagi, Point & Figure):** throw away the clock completely and draw a new brick, line, or `X`/`O` column *only* when price moves by a fixed box size (for example, ₹20). Time disappears so pure supply-demand swings stand out.
- **Arithmetic vs. Logarithmic scale:** On an arithmetic (linear) chart, a ₹100 move from ₹100 to ₹200 (+100%) looks the exact same height as a ₹100 move from ₹1,000 to ₹1,100 (+10%). On a **logarithmic** chart, equal *percentage* moves have equal vertical height—because your portfolio P&L cares about percentage returns, not rupee ticks.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For any two prices `P_0` and `P_1`, arithmetic distance and logarithmic distance are:

```text
Arithmetic Change  = P_1 - P_0
Percentage Return  = (P_1 - P_0) / P_0
Logarithmic Height = ln(P_1) - ln(P_0) = ln(P_1 / P_0)
```

Compare two moves on an Indian large-cap stock over a decade:
- Move A: `₹100 -> ₹200` -> Arithmetic = `+₹100`, Return = `+100.0%`, Log Height = `ln(2.0) = 0.693147`.
- Move B: `₹1,000 -> ₹1,100` -> Arithmetic = `+₹100`, Return = `+10.0%`, Log Height = `ln(1.1) = 0.095310`.
- Move C: `₹1,000 -> ₹2,000` -> Arithmetic = `+₹1,000`, Return = `+100.0%`, Log Height = `ln(2.0) = 0.693147`.

Notice `Log Height(A) == Log Height(C)` exactly. On an arithmetic chart, Move C looks **10 times taller** than Move A, tricking beginners into thinking a steady 15% annual compounding curve is a "parabolic bubble."

```python
from decimal import Decimal, ROUND_HALF_UP


def compare_scales(p0: Decimal, p1: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    """Return (arithmetic_diff, pct_return, log_height) using exact Decimal math."""
    arith = p1 - p0
    pct = (arith / p0) * Decimal("100")
    log_h = (p1 / p0).ln()
    q = Decimal("0.0001")
    return (
        arith.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        pct.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        log_h.quantize(q, rounding=ROUND_HALF_UP),
    )


for label, a, b in [
    ("Move A (100 -> 200)", Decimal("100"), Decimal("200")),
    ("Move B (1000 -> 1100)", Decimal("1000"), Decimal("1100")),
    ("Move C (1000 -> 2000)", Decimal("1000"), Decimal("2000")),
]:
    diff, pct, log_h = compare_scales(a, b)
    print(f"{label:22s} | Arith: ₹{diff:>7} | Pct: {pct:>6}% | Log: {log_h}")
```

**Output:**

```text
Move A (100 -> 200)    | Arith: ₹ 100.00 | Pct: 100.00% | Log: 0.6931
Move B (1000 -> 1100)  | Arith: ₹ 100.00 | Pct:  10.00% | Log: 0.0953
Move C (1000 -> 2000)  | Arith: ₹1000.00 | Pct: 100.00% | Log: 0.6931
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "The chart knows everything, so ignore earnings and macro."** In reality, price discounts *known* information and current positioning. An unscheduled RBI rate hike, a US tariff shock, or an accounting fraud gaps price 20% straight through your prettiest trendline overnight—zero chart pattern prevents gap risk.
- **Myth 2: "Linear charts are fine for 10-year index studies."** Drawing a trendline on an arithmetic 10-year Nifty 50 chart connects 2015 levels (8,000) to 2025 levels (24,000) with a false steepness, causing premature trendline breaks during ordinary 8% pullbacks. Always use **log scale** whenever a chart spans more than ~20–30% price range or >1 year.
- **Myth 3: "Renko/Point & Figure bricks don't lose information."** They intentionally discard *time* and *intraday tails*. A stock that sits dead for 6 months and then crashes in 10 minutes looks identical to one that drifted gently for 6 months—deadly if you hold expiring options.

---

## 2. Dow Theory: The Architecture of Trends

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Charles Dow—co-founder of *The Wall Street Journal*—explained markets using the ocean:
1. **The Tide (Primary Trend, 1–3+ years):** Is the sea rising (bull) or going out (bear)?
2. **The Waves (Secondary Reactions, 3 weeks–3 months):** Even when the tide is coming in, individual waves rush up the beach and wash back out, erasing one-third to two-thirds of the last advance.
3. **The Ripples (Minor Fluctuations, hours–days):** Wind blowing across the surface—loud, chaotic, and mostly noise that shakes out impatient retail traders.

Dow also noticed that an economy cannot truly boom if factories make goods (Industrials) while trains and trucks sit empty (Transports). In Indian markets, the modern analogue is checking whether **Nifty 50** (broad market) and **Nifty Bank / Nifty Midcap** (credit & domestic risk appetite) confirm each other's new highs. If the headline index hits a new high only because two mega-caps rallied while financials roll over, the tide is weakening.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

The **Six Tenets of Dow Theory** form a falsifiable checklist:

```text
1. The Averages Discount Everything
   Known fundamentals, rates, and crowd expectations are embedded in price (barring Acts of God).

2. Three Trend Scales
   Primary   (1+ year)      : Tide
   Secondary (3 wks - 3 mo) : Retraces 33.3% to 66.7% (1/3 to 2/3) of prior primary swing
   Minor     (< 3 weeks)    : Intraday / daily noise

3. Three Phases of a Primary Trend
   Bull: Accumulation (smart money buys fear) -> Public Participation (trend followers) -> Excess/Distribution
   Bear: Distribution (smart money sells euphoria) -> Public Panic -> Despair/Capitulation

4. Averages Must Confirm Each Other
   Primary signal valid ONLY when both correlated indices break their prior swing high/low.

5. Volume Must Confirm the Trend
   Bull trend: volume expands on rallies, contracts on pullbacks.
   Bear trend: volume expands on sell-offs, contracts on dead-cat bounces.

6. A Trend Remains in Effect Until Definitive Reversal
   Wait for an explicit opposing Higher High / Lower Low break—never guess tops early.
```

Let's verify a **Dow Secondary Retracement & Confirmation Check** on Nifty 50 and Nifty Bank:
- Nifty 50 primary bull leg: `Low = 21,200`, `High = 24,800` -> Primary advance `= 3,600 pts`.
- Secondary reaction pulls back to `23,000`:
  - `Retracement = (24,800 - 23,000) / (24,800 - 21,200) = 1,800 / 3,600 = 50.00%` (classic Dow secondary zone: `33.33%` to `66.67%`).
- Recovery rally: Nifty 50 closes at `25,100` (`> 24,800`, new high), while Nifty Bank peaks at `52,000` (`< 53,200` prior high) -> **Non-Confirmation**!

```python
from decimal import Decimal, ROUND_HALF_UP


def dow_secondary_check(
    swing_low: Decimal,
    swing_high: Decimal,
    pullback_low: Decimal,
    idx_a_new: Decimal,
    idx_a_prev_high: Decimal,
    idx_b_new: Decimal,
    idx_b_prev_high: Decimal,
) -> dict[str, object]:
    advance = swing_high - swing_low
    retrace_pct = ((swing_high - pullback_low) / advance) * Decimal("100")
    retrace_pct = retrace_pct.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    in_dow_zone = Decimal("33.33") <= retrace_pct <= Decimal("66.67")
    confirmed = (idx_a_new > idx_a_prev_high) and (idx_b_new > idx_b_prev_high)
    return {
        "advance_pts": advance,
        "retracement_pct": retrace_pct,
        "valid_secondary_zone": in_dow_zone,
        "index_confirmed": confirmed,
    }


res = dow_secondary_check(
    swing_low=Decimal("21200"),
    swing_high=Decimal("24800"),
    pullback_low=Decimal("23000"),
    idx_a_new=Decimal("25100"),
    idx_a_prev_high=Decimal("24800"),
    idx_b_new=Decimal("52000"),
    idx_b_prev_high=Decimal("53200"),
)
print(res)
```

**Output:**

```text
{'advance_pts': Decimal('3600'), 'retracement_pct': Decimal('50.00'), 'valid_secondary_zone': True, 'index_confirmed': False}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Built-in Defect — Significant Lag:** Dow Theory *deliberately* refuses to call the exact bottom or top. Waiting for a secondary pullback, a higher low, and dual-index confirmation routinely gives up the first **20%–25%** of a new bull or bear market. That is a feature (avoiding whipsaws), not a bug—unless you misuse Dow Theory for short-term intraday scalping.
- **Defect — Closing-Price Only & Modern Sector Shifts:** Classical Dow used daily closing prices of Railroads and Industrials. Today's markets are software-, services-, and liquidity-driven; blindly checking US Railroads to confirm Nasdaq 100 misses modern capital flows. Always pair economically linked benchmarks (e.g., Nifty 50 + Nifty Bank or Equal-Weight Nifty 500).
- **Myth: "A 15% drop means the bull market is dead."** Under Dow Theory, a sharp 15% drop that retraces 45% of the prior advance and holds above the last major Higher Low is still a **secondary reaction** inside an intact primary bull market.

---

## 3. Market Structure, Trendlines & Support/Resistance Zones

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Picture a climber walking up a staircase. Every step puts their foot on a **higher ledge** (Higher Low) and reaches a **higher railing** (Higher High). As long as they never slip below the previous ledge, they are still climbing. The moment they fall *through* the last ledge and close beneath it, the climb has broken—that is a **Break of Structure (BoS)**.

Now ask: *why* does **Support** (a floor) or **Resistance** (a ceiling) exist at all? It is not magic geometry; it is **human memory and trapped inventory**. Suppose institutions and retail traders bought RELIANCE around ₹2,750, and price rallied to ₹2,960 before falling back to ₹2,750:
- Traders who missed the rally say: *"If it ever comes back to ₹2,750, I'm buying!"* (resting limit bids).
- Shorts who sold at ₹2,750 and sweated through ₹2,960 say: *"Thank goodness, let me buy back at breakeven!"* (short-covering bids).

And what happens if price smashes *below* ₹2,750 and stays there? Every buyer from ₹2,750 is now sitting on a painful loss, praying for price to bounce back to ₹2,750 so they can sell and get out even. **Old Support becomes New Resistance**—this is **Role Reversal** (also called Polarity Principle).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Formal definitions of swing structure and trend state:

```text
Uptrend   : H_n > H_{n-1}  AND  L_n > L_{n-1}   (Higher Highs & Higher Lows)
Downtrend : H_n < H_{n-1}  AND  L_n < L_{n-1}   (Lower Highs & Lower Lows)
Range     : Swing highs cluster inside [R_low, R_high] and lows inside [S_low, S_high]

Bullish-to-Bearish BoS : Close < last confirmed Higher Low (L_k)
Bearish-to-Bullish BoS : Close > last confirmed Lower High (H_k)

Reward-to-Risk Ratio (Role Reversal Long):
  Risk   = Entry - Stop_Below_Zone
  Reward = Target_Swing_High - Entry
  R:R    = Reward / Risk
```

Let's evaluate a RELIANCE swing sequence and role-reversal trade setup:
- Swings: `L1=₹2,600`, `H1=₹2,750`, `L2=₹2,660`, `H2=₹2,880`, `L3=₹2,770`, `H3=₹2,960`.
- Notice former resistance zone `₹2,740–₹2,760` (around `H1`) flipped into support at `L3` (`₹2,770`).
- Entry near retest `= ₹2,760`, Invalidation stop below zone `= ₹2,720` (`Risk = ₹40`), Target at `H3 = ₹2,960` (`Reward = ₹200`) -> `R:R = 5.00`.
- If a later daily candle closes at `₹2,740 < L3 (₹2,770)`, structure prints a **Break of Structure (BoS)**.

```python
from decimal import Decimal, ROUND_HALF_UP


def classify_structure(
    highs: list[Decimal],
    lows: list[Decimal],
    latest_close: Decimal,
) -> dict[str, object]:
    hh = all(highs[i] > highs[i - 1] for i in range(1, len(highs)))
    hl = all(lows[i] > lows[i - 1] for i in range(1, len(lows)))
    lh = all(highs[i] < highs[i - 1] for i in range(1, len(highs)))
    ll = all(lows[i] < lows[i - 1] for i in range(1, len(lows)))

    if hh and hl:
        regime = "UPTREND"
        bos = latest_close < lows[-1]
    elif lh and ll:
        regime = "DOWNTREND"
        bos = latest_close > highs[-1]
    else:
        regime = "RANGE_OR_TRANSITION"
        bos = False

    return {"regime": regime, "last_key_low": lows[-1], "bos_triggered": bos}


def role_reversal_rr(entry: Decimal, stop: Decimal, target: Decimal) -> Decimal:
    risk = entry - stop
    reward = target - entry
    return (reward / risk).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


state = classify_structure(
    highs=[Decimal("2750"), Decimal("2880"), Decimal("2960")],
    lows=[Decimal("2600"), Decimal("2660"), Decimal("2770")],
    latest_close=Decimal("2740"),
)
rr = role_reversal_rr(Decimal("2760"), Decimal("2720"), Decimal("2960"))
print(f"Structure: {state}")
print(f"Role-reversal R:R = {rr}R")
```

**Output:**

```text
Structure: {'regime': 'UPTREND', 'last_key_low': Decimal('2770'), 'bos_triggered': True}
Role-reversal R:R = 5.00R
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "Support is an exact single price, like ₹2,750.00."** Institutional limit orders sit in **zones** (e.g., ₹2,740–₹2,765), and liquidity-seeking algorithms routinely wick ₹10 below obvious retail levels to trigger clustered stop-losses (**stop hunts / false breakdowns**) before reversing higher. Always draw S/R as shaded *zones* and require a *closing* break—or ATR buffer—for invalidation.
- **Myth 2: "The more times support is tested, the stronger it gets."** The opposite is true! Every test of ₹2,750 absorbs more resting buy orders. By the 4th or 5th bounce without making a strong Higher High, the bids are depleted—just like a battering ram hitting the same castle gate.
- **Myth 3: "Redrawing trendlines to fit the last two candles."** A valid trendline requires at least **two** distinct swing points and is *confirmed* by a **third** touch. Steep >60-degree trendlines are unsustainable and usually signal exhaustion rather than durable trend support.

---

## 4. Japanese Candlesticks in Context

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Every candlestick is a 1-day (or 1-hour) newspaper headline of a boxing match between **Bulls** (buyers) and **Bears** (sellers):
- **Real Body** (`|Close - Open|`): who won the round and by how much.
- **Upper Wick / Shadow** (`High - max(Open, Close)`): how high buyers pushed before sellers punched them back down.
- **Lower Wick / Shadow** (`min(Open, Close) - Low`): how deep sellers drove price before buyers stepped in and rescued it.

Think of the iconic patterns as stories, not flashcards to memorize:
- **Marubozu** (almost no wicks, huge body): total domination from opening bell to closing bell.
- **Doji** (`Open ≈ Close`): a dead-even stalemate—indecision that matters *only* after a strong trend or at major S/R.
- **Hammer** (small body at the top, long lower wick `>= 2× body`, after a **downtrend**): sellers crashed price all day, then aggressive institutional buyers absorbed everything and closed near the high.
- **Shooting Star** (inverted Hammer after an **uptrend**): buyers tried to break out and got slammed back to the open.
- **Bullish/Bearish Engulfing** (2 bars): today's real body completely swallows yesterday's opposing real body—momentum flipped violently.
- **Harami** (2 bars, "pregnant"): a tiny inside body tucked inside yesterday's giant body—volatility contraction warning that the trend is pausing.
- **Morning Star / Evening Star** (3 bars): big trend bar -> small indecision star -> big reversal bar closing well past the midpoint of Bar 1.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Rather than eyeballing candles subjectively, express candlestick anatomy with exact `Decimal` ratios:

```text
Range      = High - Low
Body       = |Close - Open|
Upper_Wick = High - max(Open, Close)
Lower_Wick = min(Open, Close) - Low

Hammer (requires prior downtrend):
  Range > 0
  Lower_Wick >= 2 * Body
  Upper_Wick <= Body
  Body / Range <= 0.30

Bullish Engulfing (requires prior downtrend):
  Bar 1 bearish : C1 < O1
  Bar 2 bullish : C2 > O2
  Engulfs body  : O2 <= C1  AND  C2 >= O1
```

Concrete NSE example on **HDFCBANK** after a 6-day pullback into support:
- Bar: `O = ₹1,620`, `H = ₹1,632`, `L = ₹1,568`, `C = ₹1,628`.
  - `Range = 1,632 - 1,568 = ₹64`.
  - `Body = |1,628 - 1,620| = ₹8` (`12.50%` of range).
  - `Lower_Wick = 1,620 - 1,568 = ₹52` (`6.50×` body, `81.25%` of range).
  - `Upper_Wick = 1,632 - 1,628 = ₹4` (`0.50×` body).
- Two-bar Bullish Engulfing:
  - Bar 1: `O1 = ₹1,650`, `C1 = ₹1,620` (bearish body = `₹30`).
  - Bar 2: `O2 = ₹1,615`, `C2 = ₹1,660` (bullish body = `₹45`, `1,615 <= 1,620` and `1,660 >= 1,650`).

```python
from decimal import Decimal, ROUND_HALF_UP


def classify_hammer(
    o: Decimal, h: Decimal, l: Decimal, c: Decimal, prior_downtrend: bool
) -> dict[str, object]:
    rng = h - l
    body = abs(c - o)
    upper = h - max(o, c)
    lower = min(o, c) - l
    body_pct = ((body / rng) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    is_hammer = (
        prior_downtrend
        and rng > Decimal("0")
        and body > Decimal("0")
        and lower >= Decimal("2") * body
        and upper <= body
        and (body / rng) <= Decimal("0.30")
    )
    return {
        "range": rng,
        "body": body,
        "body_pct_of_range": body_pct,
        "lower_wick": lower,
        "upper_wick": upper,
        "valid_hammer": is_hammer,
    }


def is_bullish_engulfing(
    o1: Decimal, c1: Decimal, o2: Decimal, c2: Decimal, prior_downtrend: bool
) -> bool:
    return prior_downtrend and (c1 < o1) and (c2 > o2) and (o2 <= c1) and (c2 >= o1)


print(classify_hammer(Decimal("1620"), Decimal("1632"), Decimal("1568"), Decimal("1628"), True))
print(
    "Bullish Engulfing:",
    is_bullish_engulfing(Decimal("1650"), Decimal("1620"), Decimal("1615"), Decimal("1660"), True),
)
```

**Output:**

```text
{'range': Decimal('64'), 'body': Decimal('8'), 'body_pct_of_range': Decimal('12.50'), 'lower_wick': Decimal('52'), 'upper_wick': Decimal('4'), 'valid_hammer': True}
Bullish Engulfing: True
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "A Hammer anywhere on the chart is a buy signal."** A Hammer printing in the middle of a choppy sideways range has **zero statistical edge** (roughly 50/50 coin flip). Candlestick patterns are *contextual triggers*: they carry signal only at **major S/R zones, after an extended trend, and accompanied by above-average volume**.
- **Myth 2: "A Doji guarantees a reversal."** A Doji means *pause*, not *reversal*. In strong institutional uptrends, Dojis frequently act as 1-day breathers before price explodes higher. Never fade a trend on a single Doji without a confirmation close on the next bar.
- **Myth 3: "5-minute candlesticks work just as well as daily candlesticks."** On 1-minute or 5-minute charts, single large algorithmic orders create random wicks that mimic Hammers and Shooting Stars constantly. Signal-to-noise ratio rises dramatically on Daily and Weekly timeframes because each bar aggregates full-session institutional auction consensus.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and answer these four questions aloud in plain English:

1. **Macro vs. Technicals:** If your macro research says Indian IT faces US recession headwinds, why might you still wait for a technical Break of Structure before shorting instead of selling immediately?
2. **Log Scale Proof:** Explain to a friend why a rally from ₹50 to ₹100 and a rally from ₹500 to ₹1,000 must occupy the exact same vertical height on a long-term chart.
3. **Why S/R Reverses Roles:** Without using any technical jargon, explain the human psychology of *trapped buyers* that turns old support into new resistance.
4. **Context Filter:** Two stocks print identical Hammer candles today. Stock A is down 18% touching a 6-month support zone on 2.5× volume; Stock B is flat in mid-range on 0.6× volume. Which one matters and why?

### Structural Price-Action Decision Map

```text
  [ Macro + Fundamental Direction ]
                 |
                 v
     [ Primary Trend (Dow Tide) ]
      (Log Chart + Index Confirm)
                 |
        +--------+--------+
        |                 |
   [ Uptrend: HH/HL ]  [ Downtrend: LH/LL ]
        |                 |
        v                 v
  Wait for Secondary   Wait for Counter-Trend
  Pullback into S/R    Bounce into Former Support
  Zone (33%-67%)       (Now Resistance Zone)
        |                 |
        +--------+--------+
                 |
                 v
  [ Candlestick Trigger + Volume Expansion ]
  (Hammer / Engulfing / Star — NEVER isolated)
                 |
                 v
  [ Exact Invalidation Level (BoS / Zone Edge) ]
  --> Size position strictly by Risk = Entry - Stop
```

---

## Tantra Verification Lab

### Lab Goal
Build a reproducible, zero-float **Market Structure & Candlestick Scanner** on synthetic Tantra trending bars (`trending_bars`) and cross-check trend direction using Tantra's `SMA` indicator (mirroring `tantra-examples/examples/02_indicators.py`).

### Verification Script

```python
from decimal import Decimal
from tantra.indicators import SMA
from tantra_examples import SampleInstruments, trending_bars

inst = SampleInstruments.nifty()
bars = trending_bars(inst, count=60)

sma20 = SMA(20)
hammers = 0
engulfings = 0
above_sma_count = 0

for idx, bar in enumerate(bars):
    o = Decimal(str(bar.open))
    h = Decimal(str(bar.high))
    l = Decimal(str(bar.low))
    c = Decimal(str(bar.close))

    sma_val = sma20.add(c)
    if sma_val is not None and c > sma_val:
        above_sma_count += 1

    rng = h - l
    body = abs(c - o)
    lower_wick = min(o, c) - l
    upper_wick = h - max(o, c)

    if rng > Decimal("0") and body > Decimal("0"):
        if lower_wick >= Decimal("2") * body and upper_wick <= body and (body / rng) <= Decimal("0.30"):
            hammers += 1

    if idx > 0:
        prev = bars[idx - 1]
        po, pc = Decimal(str(prev.open)), Decimal(str(prev.close))
        if pc < po and c > o and o <= pc and c >= po:
            engulfings += 1

swing_high = max(Decimal(str(b.high)) for b in bars)
swing_low = min(Decimal(str(b.low)) for b in bars)
final_close = Decimal(str(bars[-1].close))

print(f"Instrument       : {inst}")
print(f"Bars scanned     : {len(bars)}")
print(f"Price range      : {swing_low} -> {swing_high}")
print(f"Final close      : {final_close} | SMA(20): {sma20.value()}")
print(f"Closes > SMA(20) : {above_sma_count} (out of {len(bars) - 19} post-warmup bars)")
print(f"Hammer bars      : {hammers} | Bullish Engulfing bars: {engulfings}")
```

### Expected Output
- `Bars scanned : 60`
- `SMA(20)` returns `None` for the first 19 bars (warm-up hygiene) and a valid `Decimal` from bar 20 onward.
- In a trending series, `Closes > SMA(20)` represents the majority of post-warmup bars, while candlestick triggers remain selective (confirming they are rare events, not every-bar noise).

### Perturbation Challenge
Replace `trending_bars(inst, count=60)` with `synthetic_bars(inst, count=60)` and add a strict **Break of Structure (BoS)** detector that tracks rolling 5-bar pivot highs and lows. Count how many false BoS alerts occur in a choppy series vs. a trending series—and observe why Dow Theory requires closing confirmation and volume.

### Hand-in Checklist
- [ ] All OHLC values handled strictly as `Decimal` (zero `float` arithmetic).
- [ ] Verified `SMA(20)` warm-up returns `None` before bar 20.
- [ ] Cross-checked against `tantra-examples/examples/02_indicators.py`.

---

## Practice Problems

1. **Log vs. Arithmetic Distortion:** Stock X rises from ₹250 to ₹500 in Year 1, then from ₹500 to ₹750 in Year 2. Compute the arithmetic change, percentage return, and natural-log height for both years. Which year delivered the stronger economic gain?
2. **Dow Secondary Retracement:** Nifty Midcap 100 rallies from `42,000` to `54,000`, then falls to `49,200`. What percentage of the primary move did it retrace? Does this sit inside Dow's normal secondary reaction zone?
3. **Market Structure & BoS:** A stock prints swing lows at `₹810`, `₹845`, `₹890` and swing highs at `₹880`, `₹925`, `₹970`. Price then drops intraday to `₹882` and closes at `₹898`. Has a closing Break of Structure occurred? What if the next day closes at `₹878`?
4. **Role Reversal R:R:** Former resistance at `₹1,140–₹1,150` breaks out to `₹1,270` and pulls back to `₹1,150`. You buy at `₹1,150`, place your invalidation stop at `₹1,126`, and target `₹1,270`. Compute your rupee risk per share, rupee reward per share, and R-multiple (`R:R`).
5. **Candlestick Ratio Audit:** Classify the following daily candle after a 3-week uptrend into major resistance: `O = ₹450`, `H = ₹488`, `L = ₹446`, `C = ₹454`. Compute Range, Body, Upper Wick, and Lower Wick, and name the pattern.

### Solutions

1. **Year 1 (`250 -> 500`):** Arith `= +₹250`, Pct `= +100.00%`, Log `= ln(2) = 0.6931`. **Year 2 (`500 -> 750`):** Arith `= +₹250`, Pct `= +50.00%`, Log `= ln(1.5) = 0.4055`. Year 1 was economically twice the percentage gain (and 1.71× the log move), even though both look identical on an arithmetic chart.
2. Primary advance `= 54,000 - 42,000 = 12,000 pts`. Pullback `= 54,000 - 49,200 = 4,800 pts`. Retracement `= 4,800 / 12,000 = 40.00%`. Yes—`40.00%` lies squarely inside Dow's `33.33%–66.67%` secondary reaction zone.
3. Intraday dip to `₹882` closing at `₹898` (`> ₹890`) is a **liquidity sweep / rejection**, NOT a closing BoS. A subsequent daily close at `₹878` (`< ₹890`, the last Higher Low) triggers a **confirmed Bearish BoS**.
4. `Risk = 1,150 - 1,126 = ₹24/share`. `Reward = 1,270 - 1,150 = ₹120/share`. `R:R = 120 / 24 = 5.00R`.
5. `Range = 488 - 446 = ₹42`; `Body = |454 - 450| = ₹4` (`9.52%` of range); `Upper Wick = 488 - 454 = ₹34` (`8.5×` body); `Lower Wick = 450 - 446 = ₹4` (`1.0×` body). After an uptrend into resistance, this is a textbook **Shooting Star** (buyers rejected violently at highs).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. How does an ITPM-style institutional desk combine fundamentals and technicals? | Technicals pick stocks; fundamentals time entries | Macro/fundamentals set direction; technicals time entry, exit & risk | Only technicals are used; fundamentals are ignored | Both are averaged into one RSI score | **B** |
| 2. Why are logarithmic price scales mandatory for multi-year charts? | They hide volume spikes | Equal vertical distances represent equal percentage returns | They eliminate overnight gaps | They automatically compute moving averages | **B** |
| 3. Which chart type ignores time completely and plots only fixed price-step reversals? | OHLC Bar | Candlestick | Point & Figure / Renko | Line chart | **C** |
| 4. Under Dow Theory, a healthy secondary reaction typically retraces what share of the prior primary swing? | 5% to 10% | 10% to 20% | 33.3% to 66.7% | 90% to 100% | **C** |
| 5. Nifty 50 prints a new primary high while Nifty Bank makes a Lower High. Dow Theory calls this: | Confirmed breakout | Non-confirmation warning | Accumulation phase | Role reversal | **B** |
| 6. What creates the Polarity Principle (old support flipping into new resistance)? | Fibonacci ratios | Trapped longs selling at breakeven when price returns to their entry zone | Exchange circuit breakers | Random walk drift | **B** |
| 7. A small real body at the top of a long lower wick (`>= 2× body`) appearing *after a downtrend at support* is a: | Shooting Star | Bullish Marubozu | Hammer | Bearish Harami | **C** |
| 8. What is the single most common retail error with Japanese candlesticks? | Using Decimal arithmetic | Trading single-bar patterns in mid-range without trend, S/R, or volume context | Checking daily charts | Waiting for confirmation | **B** |

---

## Glossary

- **Break of Structure (BoS):** A decisive closing break beyond the most recent confirmed Higher Low (in an uptrend) or Lower High (in a downtrend), signaling a structural shift in trend control.
- **Dow Theory:** The foundational 6-tenet framework classifying price into primary, secondary, and minor trends and requiring index and volume confirmation.
- **Japanese Candlestick:** A visual OHLC bar encoding the Open-to-Close battle as a shaded real body and intraday rejections as upper and lower wicks.
- **Logarithmic Scale:** A chart y-axis where equal vertical spacing corresponds to equal multiplicative (percentage) changes rather than equal rupee changes.
- **Market Structure:** The objective sequence of swing highs and swing lows (`HH/HL` vs. `LH/LL`) that defines trend direction without lagging indicators.
- **Non-Confirmation:** A Dow Theory warning where one benchmark index achieves a new swing extreme while its correlated peer fails to do so.
- **Point & Figure / Renko:** Time-independent charting methods that plot new columns or bricks only when price moves by a specified box size.
- **Real Body:** The absolute distance between Open and Close (`|Close - Open|`) of a candlestick.
- **Role Reversal (Polarity Principle):** The behavioral tendency for broken support zones to act as overhead resistance (and broken resistance to act as support) due to trapped positioning.
- **Support / Resistance Zone:** A price band—not a razor-thin line—where concentrated institutional buying (demand) or selling (supply) repeatedly halts or reverses price.

---

**Next:** [4.2 — Chart Patterns, Gaps, Volume, Sentiment & Market Cycles](02-patterns-gaps-volume-cycles.md)
