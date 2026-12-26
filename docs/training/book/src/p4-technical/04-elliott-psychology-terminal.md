# 4.4 — Elliott Wave, Crowd Psychology, Terminal Ops & Paper Trading

> **Part IV:** Technical Analysis & Execution Mechanics (CFTe I/II Core)  
> **Focus:** Elliott Wave rules & alternate counts, Alexander Elder's crowd/individual psychology & behavioral biases, Indian/modern terminal execution mechanics, and fixed-fractional paper-trading journal discipline  
> **PLO:** Audit any wave count with the three inviolable rules, neutralize behavioral biases before they blow up an account, execute orders cleanly without microstructure mistakes, and run a disciplined R-multiple paper-trading loop  
> **Prerequisites:** [4.3 — The Mathematics Behind Technical Indicators & System Design](03-indicators-math.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Structure market moves into **Elliott Wave 5-wave motive impulses (`1-2-3-4-5`)** and **3-wave corrections (`A-B-C`)**, enforce the **three inviolable rules** programmatically, and maintain a **primary + alternate count**.
2. Diagnose and build operational circuit breakers against core **behavioral biases** (loss aversion, disposition effect, confirmation bias, FOMO, revenge trading, anchoring) drawing on Alexander Elder's individual and crowd psychology framework.
3. Operate modern and Indian brokerage terminals (**ODIN/NEST** & web platforms) safely—mastering market depth, order types (**CNC / MIS / NRML**, Bracket/Cover orders), **pre-open & closing auctions**, **freeze quantities**, and **order-book slippage**.
4. Execute a complete **Paper-Trading & Journal Discipline** loop: pre-trade checklist, fixed-fractional risk sizing, daily **R-multiple** logging, and structured post-trade review.

---

## 1. The Elliott Wave Principle: Fractals, Three Inviolable Rules & Alternate Counts

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Look closely at a fern leaf or a broccoli floret: each tiny branch looks like a miniature copy of the whole plant. In the 1930s, Ralph Nelson Elliott proposed that crowd optimism and pessimism move markets in the same **fractal rhythm**:
- **Five waves forward (`1-2-3-4-5`)** in the direction of the larger trend (**Motive / Impulse**):
  - **Wave 1:** Quiet start; most people still think it's a bear-market bounce.
  - **Wave 2:** Scary pullback testing conviction (often retracing `50%` or `61.8%` of Wave 1).
  - **Wave 3:** The powerhouse wave—strong earnings, institutional chasing, biggest volume, often `1.618×` Wave 1.
  - **Wave 4:** Sideways or shallow profit-taking (`38.2%` of Wave 3).
  - **Wave 5:** Late retail euphoria—price hits a final high while momentum (RSI/MACD) often diverges.
- **Three waves back (`A-B-C`)** correcting the entire 5-wave advance:
  - **Wave A:** Sharp first drop dismissed as "buy the dip."
  - **Wave B:** Bull trap bounce on weaker breadth.
  - **Wave C:** Broad capitulation finishing the correction.

Elliott Wave gets a bad reputation because amateur wave counters redraw letters every afternoon. Professionals avoid that trap by obeying **three inviolable rules** (break one, and your count is dead instantly!) and always carrying both a **Primary Count** and an **Alternate Count** with an exact price level that flips one to the other.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Three Inviolable Rules of a Bullish Motive Impulse (Start=P0, W1..W5):
  Rule 1: Wave 2 NEVER retraces more than 100% of Wave 1
          --> W2_Low > P0
  Rule 2: Wave 3 is NEVER the shortest among Waves 1, 3, and 5
          --> len(W3) >= min(len(W1), len(W5))   (typically W3 is the longest)
  Rule 3: Wave 4 NEVER enters the price territory of Wave 1 (standard impulse)
          --> W4_Low > W1_High

Common Fibonacci Guidelines (guidelines, NOT hard rules):
  W2 retracement ≈ 50.0% - 61.8% of W1
  W3 length      ≈ 1.618 * len(W1)
  W4 retracement ≈ 38.2% of W3
  W5 length      ≈ 1.000 * len(W1)  (or 0.618 * (W1 + W3))
```

Worked verification on an NSE index impulse:
- `P0 = ₹1,000.00`, `W1_High = ₹1,200.00` (`len W1 = ₹200.00`).
- `W2_Low = ₹1,076.40` (retraces `61.8%` of W1; `1,076.40 > 1,000` -> **Rule 1 PASS**).
- `W3_High = ₹1,400.00` (`len W3 = 1,400.00 - 1,076.40 = ₹323.60 = 1.618 × 200`).
- `W4_Low = ₹1,276.40` (retraces `38.2%` of W3; `1,276.40 > 1,200.00` -> **Rule 3 PASS**).
- `W5_High = ₹1,476.40` (`len W5 = ₹200.00 = 1.00 × W1`). Compare `(200, 323.60, 200)`: W3 is longest -> **Rule 2 PASS**.

```python
from decimal import Decimal, ROUND_HALF_UP


def validate_bullish_impulse(
    p0: Decimal, w1: Decimal, w2: Decimal, w3: Decimal, w4: Decimal, w5: Decimal
) -> dict[str, object]:
    len1 = w1 - p0
    len3 = w3 - w2
    len5 = w5 - w4

    rule1 = w2 > p0
    rule2 = not (len3 < len1 and len3 < len5)
    rule3 = w4 > w1

    q = Decimal("0.001")
    return {
        "valid_impulse": rule1 and rule2 and rule3,
        "rules": {"R1_w2_above_p0": rule1, "R2_w3_not_shortest": rule2, "R3_w4_no_w1_overlap": rule3},
        "w2_retrace_ratio": ((w1 - w2) / len1).quantize(q, ROUND_HALF_UP),
        "w3_to_w1_ratio": (len3 / len1).quantize(q, ROUND_HALF_UP),
        "w4_retrace_ratio": ((w3 - w4) / len3).quantize(q, ROUND_HALF_UP),
    }


print(
    validate_bullish_impulse(
        p0=Decimal("1000.00"),
        w1=Decimal("1200.00"),
        w2=Decimal("1076.40"),
        w3=Decimal("1400.00"),
        w4=Decimal("1276.40"),
        w5=Decimal("1476.40"),
    )
)
```

**Output:**

```text
{'valid_impulse': True, 'rules': {'R1_w2_above_p0': True, 'R2_w3_not_shortest': True, 'R3_w4_no_w1_overlap': True}, 'w2_retrace_ratio': Decimal('0.618'), 'w3_to_w1_ratio': Decimal('1.618'), 'w4_retrace_ratio': Decimal('0.382')}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "Elliott Wave predicts exact turning points months ahead."** In real time, multiple valid wave counts almost always coexist. The real value of Elliott Wave is **asymmetric risk definition**: entering a suspected Wave 3 breakout with a hard invalidation stop right under Wave 2 (`Rule 1` level) gives clean, quantifiable risk—whereas trying to short "Wave 5" early can blow you up if Wave 5 extends!
- **Myth 2: "Hindsight wave labeling proves the method works."** Anyone can label a 2020 chart after the fact. Never trust an Elliott analysis that omits its **invalidation price** and **alternate count**.
- **Edge Case — Diagonal Triangles:** In rare *Leading* or *Ending Diagonals* (wedge-shaped Waves 1 or 5), Wave 4 is permitted to overlap Wave 1 territory—the sole classical exception to Rule 3.

---

## 2. Trading Psychology & Behavioral Biases (Elder's Framework)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine giving a Formula 1 car to a driver who slams the brakes every time the speedometer looks scary and floors the gas whenever another car passes them. The engine isn't broken—the **driver's nervous system** is! Dr. Alexander Elder (*Trading for a Living*) observed that markets are giant crowds of human nervous systems plugged into flashing green and red prices, and the brain evolved to survive lions on the savannah—**not** probabilistic financial markets.

Six behavioral bugs destroy retail accounts:
1. **Loss Aversion (Kahneman & Tversky):** Losing ₹10,000 hurts roughly **2.25×** more intensely than winning ₹10,000 feels good.
2. **Disposition Effect:** Because locking in a loss feels emotionally unbearable while locking in a small gain feels safe, retail traders **cut winners early** (`+1R`) and **hold losers hoping they come back** (`-3R`).
3. **Confirmation Bias:** Once you buy a stock, you read only bullish news and ignore a screaming Break of Structure on the chart.
4. **FOMO (Fear of Missing Out):** Chasing a stock after it already rallied 12% in two days—buying right where disciplined early entrants are taking profits.
5. **Revenge Trading:** Doubling position size immediately after a losing trade to "win your money back" before the market closes.
6. **Anchoring:** Refusing to sell a broken stock at ₹700 because *"it used to be ₹1,200"* or *"my purchase price was ₹950"*—the market does not know or care what price you paid!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

The Disposition Effect is not just "bad vibes"—it flips a high-accuracy trader into a mathematically **negative-expectancy** account:

```text
Expectancy (in R-multiples):
  E(R) = (Win_Rate * Avg_Win_R) - (Loss_Rate * Avg_Loss_R)

Trader A (Disposition Effect: 60% win rate, cuts winners at +1.0R, holds losers to -3.0R):
  E_A = (0.60 * 1.0) - (0.40 * 3.0) = +0.60 - 1.20 = -0.60R per trade  (RUIN!)

Trader B (Disciplined: 40% win rate, cuts losers at -1.0R, lets winners run to +3.0R):
  E_B = (0.40 * 3.0) - (0.60 * 1.0) = +1.20 - 0.60 = +0.60R per trade  (PROFITABLE!)
```

```python
from decimal import Decimal, ROUND_HALF_UP


def expectancy_r(win_rate: Decimal, avg_win_r: Decimal, avg_loss_r: Decimal) -> Decimal:
    loss_rate = Decimal("1") - win_rate
    val = (win_rate * avg_win_r) - (loss_rate * avg_loss_r)
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


e_disposition = expectancy_r(Decimal("0.60"), Decimal("1.00"), Decimal("3.00"))
e_disciplined = expectancy_r(Decimal("0.40"), Decimal("3.00"), Decimal("1.00"))
print(f"Disposition-Effect Trader (60% WR, 1R/-3R) : {e_disposition}R per trade")
print(f"Disciplined Trend Trader  (40% WR, 3R/-1R) : +{e_disciplined}R per trade")
```

**Output:**

```text
Disposition-Effect Trader (60% WR, 1R/-3R) : -0.60R per trade
Disciplined Trend Trader  (40% WR, 3R/-1R) : +0.60R per trade
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "I just need stronger willpower while staring at live P&L."** Willpower collapses under cortisol spikes! Professional desks engineer **hard mechanical guardrails** instead: pre-committed bracket/SL orders, hiding rupee P&L during open trades (viewing only `R` and chart structure), and **Elder's 6% Monthly Drawdown Rule** (if realized + open risk losses hit 6% in a calendar month, stop trading for the rest of the month—no exceptions).
- **Myth 2: "A high win rate means a great strategy."** Option-selling and Martingale strategies often boast 85%–90% win rates while hiding a `-15R` tail loss that wipes out two years of gains in one afternoon. Always evaluate **Expectancy + Tail Risk**, never win rate alone.

---

## 3. Terminal Operations & Execution Mechanics (India & Global)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Knowing how to read a chart while fumbling your brokerage terminal is like being a great chess player who accidentally knocks over their own king. Whether you sit in front of an institutional desktop terminal (**ODIN** or **NEST**) or a modern web/API platform, every trade passes through the **Exchange Matching Engine** (NSE/BSE/NASDAQ).

Key operational controls you MUST know cold before placing a single live order:
- **Market Watch & Market Depth (Level 2 Ladder):** Shows the top 5 (or 20) resting Bid and Ask prices and quantities. Clicking "Market Order" on an illiquid mid-cap sweeps through thin ask levels and hands away instant **slippage**.
- **Indian Product Codes (NSE/BSE):**
  - **CNC (Cash & Carry):** Delivery equity (100% paid upfront, no intraday auto-square-off).
  - **MIS (Margin Intraday Square-off):** Leveraged intraday product—your broker's RMS **force-liquidates** open MIS positions around 3:15–3:20 PM IST!
  - **NRML (Normal):** Overnight F&O carry positions (subject to SPAN + Exposure margin).
- **Protective Order Types:**
  - **SL-Limit (Stop-Loss Limit):** Triggers at `Trigger Price` and places a limit order at `Limit Price`—protects fill price, but risks non-execution in a sudden gap crash.
  - **SL-Market:** Triggers and fills immediately at best available bid/ask—guarantees exit, exposes you to slippage.
  - **Bracket Order (BO) / Cover Order (CO) / GTT (Good Till Triggered):** Bundles entry with mandatory stop-loss (and target for BO) so you never leave an unprotected position overnight.
- **NSE Auction Sessions:**
  - **Pre-Open Auction (9:00–9:08 AM IST order entry; 9:08–9:12 AM matching):** Discovers opening equilibrium price without chaotic tick-by-tick spikes.
  - **Closing Session (3:40–4:00 PM IST):** Executes at the volume-weighted average price of the final 30 minutes (`3:00–3:30 PM`).
- **Freeze Quantities:** NSE caps the maximum quantity per single F&O order (e.g., Nifty/BankNifty freeze limits) to prevent fat-finger flash crashes. Larger orders are rejected unless sliced into compliant child orders (`<= freeze_qty`).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Let's model exact **Order-Book Slippage** when a trader lazily fires a 500-share **Market Buy** into a thin mid-cap ask ladder, plus an F&O **Freeze-Quantity Slicer**:

```text
Ask Ladder:
  Level 1: 150 shares @ ₹400.00  = ₹ 60,000.00
  Level 2: 200 shares @ ₹400.50  = ₹ 80,100.00
  Level 3: 150 shares @ ₹401.40  = ₹ 60,210.00
  Total Cost (500 shares)        = ₹200,310.00
  VWAP Fill Price                = 200,310 / 500 = ₹400.62
  Slippage vs Top-of-Book        = ₹400.62 - ₹400.00 = ₹0.62/share (15.5 bps, ₹310 instant drag)
```

```python
from decimal import Decimal, ROUND_HALF_UP


def simulate_market_buy_slippage(
    qty: int, ask_levels: list[tuple[int, Decimal]]
) -> dict[str, Decimal]:
    remaining = qty
    total_cost = Decimal("0")
    top_ask = ask_levels[0][1]

    for avail, price in ask_levels:
        take = min(remaining, avail)
        total_cost += Decimal(take) * price
        remaining -= take
        if remaining == 0:
            break

    if remaining > 0:
        raise ValueError("Insufficient order-book depth to fill order")

    vwap = (total_cost / Decimal(qty)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    slip_per_share = (vwap - top_ask).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    slip_bps = ((slip_per_share / top_ask) * Decimal("10000")).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return {
        "vwap_fill": vwap,
        "slippage_per_share": slip_per_share,
        "slippage_bps": slip_bps,
        "total_slippage_inr": slip_per_share * Decimal(qty),
    }


def slice_by_freeze_qty(total_qty: int, freeze_qty: int, lot_size: int) -> list[int]:
    if total_qty % lot_size != 0 or freeze_qty % lot_size != 0:
        raise ValueError("Quantities must be exact multiples of lot_size")
    slices: list[int] = []
    rem = total_qty
    while rem > 0:
        leg = min(rem, freeze_qty)
        slices.append(leg)
        rem -= leg
    return slices


ladder = [(150, Decimal("400.00")), (200, Decimal("400.50")), (150, Decimal("401.40"))]
print("Slippage audit:", simulate_market_buy_slippage(500, ladder))
print("Freeze slices :", slice_by_freeze_qty(total_qty=3000, freeze_qty=1800, lot_size=75))
```

**Output:**

```text
Slippage audit: {'vwap_fill': Decimal('400.62'), 'slippage_per_share': Decimal('0.62'), 'slippage_bps': Decimal('15.5'), 'total_slippage_inr': Decimal('310.00')}
Freeze slices : [1800, 1200]
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Fatal Mistake 1: Using MIS by accident on a swing trade.** At 3:15 PM IST, the broker RMS dumps your position at market price with auto-square-off penalties. Always double-check product type (`CNC` vs. `MIS` vs. `NRML`) on the confirmation ticket.
- **Fatal Mistake 2: Tight SL-Limit in a fast news crash.** Setting `Trigger = ₹500.00` and `Limit = ₹499.90` feels clever until price gaps straight from `₹500.50` to `₹496.00`, leaving your limit sell unfilled while the stock falls to `₹460`. Leave a realistic marketable limit buffer (e.g., `0.3%–0.5%` on liquid stocks) or use `SL-Market` only on deep liquidity.
- **Fatal Mistake 3: Trading Market Orders in Illiquid Options.** Deep OTM options can have a ₹2 bid and ₹14 ask ("freak trades"). Always use **Limit orders** on options—never Market orders!

---

## 4. Paper-Trading & Journal Discipline (Fixed-Fractional Risk & R-Multiples)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Commercial airline pilots log hundreds of hours in a flight simulator before touching a real jet with passengers. Yet retail traders open a brokerage account on Monday morning and fire live rupees with zero checklist and zero logbook!

**Paper trading** is your flight simulator—not to prove you can "make fake money," but to prove you can follow your **Pre-Trade Checklist**, execute terminal orders without fat-fingers, and keep a brutal **R-Multiple Journal** for at least 30–50 simulated trades.

What is an **R-Multiple** (coined by Van Tharp)?
- Define **1R** = your planned initial rupee risk on a trade (`(Entry - Stop) × Qty`), capped by **fixed-fractional sizing** (typically `0.5%` to `1.0%` of account equity per trade).
- If you risk `₹5,000` (`1R`) and lose `₹5,000`, you log **`-1.0R`**. If you make `₹15,000`, you log **`+3.0R`**.
- Expressing every trade in `R` strips away account-size ego and reveals instantly whether your system has genuine mathematical edge—and whether your *execution* matched your *plan*!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Fixed-Fractional Risk Sizing:
  Risk_Rupees (1R) = Equity * Risk_Fraction      (e.g., ₹5,00,000 * 0.01 = ₹5,000)
  Risk_Per_Share   = |Entry - Stop|
  Qty              = floor( Risk_Rupees / Risk_Per_Share )

Realized R-Multiple:
  R_i = (Exit_Price - Entry_Price) * Qty / Risk_Rupees   (for longs; negated for shorts)

Journal Expectancy:
  Mean_R = sum(R_1..R_n) / n
```

Worked 5-trade paper journal (`Equity = ₹5,00,000`, `1R = ₹5,000`):
- Trade 1 setup: Entry `= ₹1,250`, Stop `= ₹1,225` (`Risk/share = ₹25`) -> `Qty = floor(5,000 / 25) = 200 shares`.
- 5-trade R-multiple log: `[-1.0R, +2.4R, -0.8R, +3.1R, -1.0R]`.
  - Net R `= +2.70R`, Mean Expectancy `= +2.70 / 5 = +0.54R/trade`, Net P&L `= 2.70 × ₹5,000 = +₹13,500` (`+2.70%`).

```python
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

q = Decimal("0.01")


def size_fixed_fractional(
    equity: Decimal, risk_frac: Decimal, entry: Decimal, stop: Decimal
) -> tuple[Decimal, Decimal]:
    risk_budget = equity * risk_frac
    risk_per_share = abs(entry - stop)
    qty = (risk_budget / risk_per_share).to_integral_value(rounding=ROUND_FLOOR)
    return risk_budget.quantize(q, ROUND_HALF_UP), qty


def audit_r_journal(r_log: list[Decimal], one_r_inr: Decimal) -> dict[str, Decimal]:
    total_r = sum(r_log, Decimal("0"))
    mean_r = (total_r / Decimal(len(r_log))).quantize(q, ROUND_HALF_UP)
    wins = sum(1 for r in r_log if r > 0)
    win_rate = (Decimal(wins) / Decimal(len(r_log)) * Decimal("100")).quantize(q, ROUND_HALF_UP)
    net_pnl = (total_r * one_r_inr).quantize(q, ROUND_HALF_UP)
    return {"total_r": total_r, "expectancy_r": mean_r, "win_rate_pct": win_rate, "net_pnl_inr": net_pnl}


one_r, qty = size_fixed_fractional(Decimal("500000"), Decimal("0.01"), Decimal("1250"), Decimal("1225"))
print(f"1R Budget: ₹{one_r} | Sized Qty: {qty} shares")
log = [Decimal("-1.0"), Decimal("2.4"), Decimal("-0.8"), Decimal("3.1"), Decimal("-1.0")]
print("Journal Summary:", audit_r_journal(log, one_r))
```

**Output:**

```text
1R Budget: ₹5000.00 | Sized Qty: 200 shares
Journal Summary: {'total_r': Decimal('2.7'), 'expectancy_r': Decimal('0.54'), 'win_rate_pct': Decimal('40.00'), 'net_pnl_inr': Decimal('13500.00')}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "Paper trading is useless because it has no emotions."** Paper trading isn't meant to simulate real-money adrenaline—it validates **operational execution, order-entry mechanics, journal hygiene, and strategy rules** cheaply. Transition to live capital via a **micro-size bridge** (`0.1%–0.25%` risk per trade for 30 trades) so your nervous system adapts gradually without career-ending damage.
- **Myth 2: "Logging only Entry, Exit, and P&L is a complete journal."** Without logging **setup tag, pre-trade thesis, invalidation level, slippage, and emotional state/rule-adherence grade (A/B/C)**, you cannot distinguish a *good process that had an unlucky `-1R` outcome* from a *bad FOMO trade that got lucky and made `+2R`*.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and walk through these four checks aloud:

1. **Wave Invalidation:** State the three inviolable Elliott Wave impulse rules from memory. If Wave 4 closes below the top of Wave 1, what must you do immediately?
2. **Expectancy vs. Ego:** Explain how a trader with a 60% win rate can steadily lose money while a trader with a 40% win rate steadily compounds wealth.
3. **Terminal Hygiene:** Why can firing a Market Order into an illiquid mid-cap or OTM option wipe out your strategy's entire theoretical edge in one second?
4. **R-Multiple Feedback Loop:** Explain why grading trades by **rule adherence + R-multiple** prevents you from reinforcing lucky bad habits.

### End-to-End Execution & Paper-Trading Feedback Loop

```text
  [ 1. Pre-Trade Checklist ]
   Macro/Trend aligned? S/R + Signal clear?
   Primary + Alternate count & exact Stop defined?
                    |
                    v
  [ 2. Fixed-Fractional Risk Sizing ]
   1R = 0.5%-1.0% Equity | Qty = floor(1R / |Entry - Stop|)
   Check Monthly Drawdown Cap (< 6%)
                    |
                    v
  [ 3. Clean Terminal Execution ]
   Verify CNC/MIS/NRML + Market Depth + Freeze Qty
   Use Limit / SL-Limit buffer (NO blind Market orders on thin books)
                    |
                    v
  [ 4. Post-Trade R-Multiple Journal ]
   Log Planned vs Actual R, Slippage (bps), Setup Tag, Mistake Tag
                    |
                    +-----> Weekly Review --> Refine Rules (NEVER revenge trade)
```

---

## Tantra Verification Lab

### Lab Goal
Initialize a Tantra `PaperSession` alongside an `InstrumentId`, feed synthetic trending bars through an `EMA(12)` / `EMA(26)` + `Atr(14)` risk-sized signal engine, and log simulated R-multiples in exact `Decimal` (following `tantra-examples/examples/basic/06_paper_trading.py`, `strategies/04_risk_management.py`, and `backtesting/01_first_backtest.py`).

### Verification Script

```python
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP
from tantra.indicators import EMA, Atr
from tantra.instrument import InstrumentId
from tantra.paper import PaperSession
from tantra_examples import SampleInstruments, trending_bars

inst = SampleInstruments.nifty()
# Verify InstrumentId & PaperSession availability in Tantra runtime
assert isinstance(inst, InstrumentId)
_session_cls = PaperSession  # See tantra-examples/examples/basic/06_paper_trading.py

bars = trending_bars(inst, count=80)
ema_fast = EMA(12)
ema_slow = EMA(26)
atr14 = Atr(period=14)

equity = Decimal("500000")
risk_frac = Decimal("0.01")
position_qty = Decimal("0")
entry_price = Decimal("0")
stop_price = Decimal("0")
one_r_risk = Decimal("0")
r_journal: list[Decimal] = []

for bar in bars:
    h = Decimal(str(bar.high))
    l = Decimal(str(bar.low))
    c = Decimal(str(bar.close))

    f_val = ema_fast.add(c)
    s_val = ema_slow.add(c)
    a_val = atr14.update(h, l, c)

    if f_val is None or s_val is None or a_val is None:
        continue

    if position_qty == Decimal("0"):
        if ema_fast.crosses_above(ema_slow) and a_val > Decimal("0"):
            stop_dist = Decimal("2") * a_val
            one_r_risk = equity * risk_frac
            qty = (one_r_risk / stop_dist).to_integral_value(rounding=ROUND_FLOOR)
            if qty > Decimal("0"):
                position_qty = qty
                entry_price = c
                stop_price = c - stop_dist
    else:
        if l <= stop_price or ema_fast.crosses_below(ema_slow):
            exit_price = stop_price if l <= stop_price else c
            pnl = (exit_price - entry_price) * position_qty
            r_mult = (pnl / one_r_risk).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            r_journal.append(r_mult)
            equity += pnl
            position_qty = Decimal("0")

print(f"Instrument     : {inst} | PaperSession class: {_session_cls.__name__}")
print(f"Closed trades  : {len(r_journal)}")
print(f"R-Multiple log : {r_journal}")
print(f"Ending equity  : ₹{equity.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
```

### Expected Output
- Confirms `InstrumentId` and `PaperSession` imports cleanly, runs zero-float fixed-fractional ATR sizing across 80 bars, and outputs a structured `R-Multiple log` plus updated ending equity.
- For full live-simulated order routing and backtest harness integration (`Strategy`, `Parameter`, `run`), run and inspect `tantra-examples/examples/basic/06_paper_trading.py`, `tantra-examples/examples/strategies/04_risk_management.py`, and `tantra-examples/examples/backtesting/01_first_backtest.py`.

### Perturbation Challenge
Add a **15 bps round-trip slippage + brokerage cost** (`Decimal("0.0015") * notional`) to every entry and exit in the loop above, and add **Elder's 6% drawdown halt** (stop opening new trades if equity drops 6% below starting equity). Observe how execution friction shifts net R-multiples.

### Hand-in Checklist
- [ ] Zero floating-point arithmetic in position sizing, stops, P&L, or R-multiples.
- [ ] Every trade pre-defines `1R` before entry and logs realized `R` on exit.
- [ ] Reviewed `tantra-examples/examples/basic/06_paper_trading.py` and `backtesting/01_first_backtest.py`.

---

## Practice Problems

1. **Elliott Wave Audit:** A trader labels a bullish impulse: `P0 = ₹500`, `W1 = ₹580`, `W2 = ₹530`, `W3 = ₹600`, `W4 = ₹585`, `W5 = ₹675`. Check all three inviolable rules. Is this a valid Elliott impulse?
2. **Disposition Effect Diagnosis:** Over 20 trades, a trader wins 13 times for an average of `+0.8R` and loses 7 times for an average of `-2.2R`. Compute their win rate, expectancy per trade (`R`), and total cumulative `R`.
3. **Order-Book Slippage:** You fire a Market Buy for 400 shares against this Ask ladder: `100 @ ₹250.00`, `150 @ ₹250.80`, `150 @ ₹252.00`. Compute your VWAP fill price, rupee slippage per share vs. top-of-book, and total slippage in basis points.
4. **Freeze Quantity Slicing:** An index option has lot size `75` and NSE freeze quantity `1,800`. You need to execute `50` lots (`3,750` qty). How many child orders are required and what are their exact sizes?
5. **Fixed-Fractional Sizing & R-Log:** Account equity is `₹12,00,000`, max risk per trade is `0.75%`. You buy a stock at `₹840` with an invalidation stop at `₹810`, and later exit at `₹915`. Calculate `1R` in rupees, exact share count, gross rupee P&L, and realized R-multiple.

### Solutions

1. Lengths: `W1 = 80`, `W3 = 600 - 530 = 70`, `W5 = 675 - 585 = 90`. Rule 1 (`530 > 500`): PASS. Rule 3 (`585 > 580`): PASS. **Rule 2: FAIL!** `W3 (70)` is strictly the shortest of `(80, 70, 90)`. The impulse count is **invalid**—re-label as corrective or alternate.
2. Win rate `= 13 / 20 = 65.0%`; Loss rate `= 35.0%`. `Expectancy = (0.65 * 0.8) - (0.35 * 2.2) = 0.52 - 0.77 = -0.25R/trade`. Total `= 20 * (-0.25R) = -5.00R`.
3. Total Cost `= (100 * 250.00) + (150 * 250.80) + (150 * 252.00) = 25,000 + 37,620 + 37,800 = ₹1,00,420`. `VWAP = 1,00,420 / 400 = ₹251.05`. Slippage `= ₹1.05/share` (`1.05 / 250 * 10,000 = 42.0 bps`, `₹420` total drag).
4. **3 child orders:** `[1800, 1800, 150]` (24 lots + 24 lots + 2 lots = 50 lots).
5. `1R = 12,00,000 * 0.0075 = ₹9,000`. Risk/share `= 840 - 810 = ₹30`. `Qty = floor(9,000 / 30) = 300 shares`. Gross P&L `= (915 - 840) * 300 = 75 * 300 = +₹22,500`. Realized `R = 22,500 / 9,000 = +2.50R`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. Which of the following is an **inviolable rule** of a standard Elliott Wave impulse? | Wave 3 must equal 2.618× Wave 1 | Wave 2 never retraces more than 100% of Wave 1 | Wave 5 must always be the longest | Wave 4 always retraces 61.8% | **B** |
| 2. Why must an Elliott Wave analyst maintain both a Primary Count and an Alternate Count? | To double brokerage commissions | Because real-time wave structures are probabilistic and need an exact invalidation trigger | To avoid using stop-losses | To predict dividend dates | **B** |
| 3. Selling winning trades too early (`+1R`) while holding losing trades hoping to break even (`-3R`) is called: | Anchoring | Disposition Effect | Gambler's Fallacy | Survivorship Bias | **B** |
| 4. Which NSE product code is automatically squared off by the broker's RMS before market close? | CNC | NRML | MIS | GTT | **C** |
| 5. What happens if you submit a single NSE index options order larger than the exchange's **freeze quantity**? | It executes at double margin | The exchange rejects the order unless sliced into compliant child orders | It converts to CNC equity | It queues for next-day pre-open | **B** |
| 6. During NSE's Pre-Open session (`9:00–9:08 AM IST`), what is the exchange's primary purpose? | Intraday scalping | Discovering an orderly opening equilibrium price via call auction | Settling expired futures | Triggering MIS auto-square-off | **B** |
| 7. Under fixed-fractional risk sizing (`1%` risk on `₹10,00,000`), if your stop distance is `₹40/share`, how many shares do you buy? | 100 | 200 | 250 | 400 | **C** |
| 8. What is the main operational advantage of logging every trade in **R-multiples**? | It hides losses from taxes | It normalizes outcomes against initial planned risk so edge and discipline are measurable | It eliminates slippage | It guarantees a 70% win rate | **B** |

---

## Glossary

- **Anchoring Bias:** Fixating on an irrelevant reference price (such as your original entry price or a stock's 52-week high) when making current risk decisions.
- **CNC / MIS / NRML:** Indian exchange product codes designating Cash-and-Carry delivery equity (`CNC`), intraday leveraged margin (`MIS`, auto-squared off), and overnight derivatives carry (`NRML`).
- **Disposition Effect:** The behavioral tendency to lock in small winners prematurely while holding onto losers to avoid realizing pain.
- **Elliott Wave Impulse:** A 5-wave directional advance (`1-2-3-4-5`) governed by three inviolable rules and followed by a 3-wave (`A-B-C`) correction.
- **Fixed-Fractional Position Sizing:** Sizing every position so that hitting your initial stop-loss costs a fixed small percentage (e.g., `0.5%–1.0%`) of current equity.
- **Freeze Quantity:** Exchange-enforced maximum quantity allowed in a single derivatives order leg to curb fat-finger market disruptions.
- **Loss Aversion:** The behavioral economics finding that financial losses produce roughly twice the psychological pain of equivalent gains.
- **Pre-Open Call Auction:** NSE's `9:00–9:15 AM IST` order-collection and equilibrium-matching window that sets the opening price cleanly.
- **R-Multiple:** Trade profit or loss expressed as a multiple of initial planned risk (`1R = |Entry - Stop| × Qty`).
- **Slippage:** The adverse price difference between expected top-of-book quote and actual volume-weighted execution fill across the order book.

---

**Next:** [5.1 — Probability, Return Distributions, Skewness, Kurtosis & Fat Tails](../p5-quant/01-probability-distributions-tails.md)
