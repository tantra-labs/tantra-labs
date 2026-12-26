# 4.2 — Chart Patterns, Gaps, Volume, Sentiment & Market Cycles

> **Part IV:** Technical Analysis & Execution Mechanics (CFTe I/II Core)  
> **Focus:** Classical reversal/continuation patterns, institutional gap taxonomy, volume/OBV/F&O open-interest dynamics, market breadth, sentiment gauges, and cycles  
> **PLO:** Translate geometric price consolidations into measured targets and hard invalidations, confirm breakouts with volume and F&O open interest, and spot crowd-sentiment extremes before reversals  
> **Prerequisites:** [4.1 — Dow Theory, Market Structure, Trends, S/R & Candlesticks](01-dow-trends-candlesticks.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Distinguish **reversal patterns** (Head & Shoulders, Double/Triple Tops & Bottoms, Rounding) from **continuation patterns** (Ascending/Descending/Symmetrical Triangles, Flags, Pennants, Wedges) and calculate exact **measured-move targets** and invalidation stops.
2. Classify the four **Gap types** (Common, Breakaway, Runaway/Measuring, Exhaustion) through the lens of overnight institutional order imbalance.
3. Combine **Volume, On-Balance Volume (OBV), Market Breadth** (Advance-Decline line, % stocks above 200-DMA), and the Indian F&O **4-Quadrant Price + Open Interest matrix** to separate genuine accumulation from hollow short-covering rallies.
4. Interpret contrarian **Sentiment indicators** (Put-Call Ratio, India VIX implied daily/monthly moves) and avoid fading strong trends too early.
5. Summarize structural **Market Cycles** (seasonal/time cycles, Benner/Dewey overview) and preview **Market Profile / Value Area** auction theory.

---

## 1. Classical Chart Patterns: Reversal vs. Continuation

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine two tug-of-war teams pulling a rope across a mud pit.
- A **Continuation Pattern** (Flag, Pennant, Ascending Triangle) is a **water break**. One team already dragged the other 20 meters, pauses for 10 seconds to catch its breath while the rope barely moves backward, and then resumes pulling in the *exact same direction*.
- A **Reversal Pattern** (Head & Shoulders, Double Top, Rounding Bottom) is a **slow transfer of power**. The winning team tries one last giant yank (the Head), slips back to the center line (the Neckline), tries a weaker pull (the Right Shoulder), and finally loses its grip—causing the rope to snap in the *opposite* direction.

Why do **measured-move targets** work often enough to matter? Because the height of a pattern measures the **size of the trapped crowd**. When a ₹24-tall Head & Shoulders top breaks its neckline, everyone who bought inside that ₹24 distribution box is suddenly underwater and forced to liquidate—supplying roughly ₹24 of downward fuel.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Every classical pattern must be specified by three exact numbers before you risk a rupee: **Trigger**, **Invalidation**, and **Measured Target**.

```text
Head & Shoulders Top (Bearish Reversal):
  Height H        = Head_High - Neckline
  Trigger         = Close < Neckline  (on expanding volume)
  Measured Target = Neckline - H
  Invalidation    = Above Right_Shoulder_High

Bull Flag (Bullish Continuation):
  Pole Height P   = Flagpole_High - Flagpole_Low
  Trigger         = Close > Upper_Flag_Boundary
  Measured Target = Breakout_Price + P   (aggressive)
                    or Flag_Low + P      (conservative)
  Invalidation    = Below Flag_Low
```

Two concrete NSE examples:
1. **Head & Shoulders Top on TATASTEEL:** Left Shoulder = `₹168`, Neckline = `₹156`, Head = `₹180`, Right Shoulder = `₹170`.
   - `H = 180 - 156 = ₹24`.
   - Short on neckline breakdown at `₹156`, stop above Right Shoulder at `₹171` (`Risk = ₹15`), Measured Target `= 156 - 24 = ₹132` (`Reward = ₹24`) -> `R:R = 24 / 15 = 1.60R`.
2. **Bull Flag on INFY:** Flagpole rises from `₹1,420` to `₹1,620` (`P = ₹200`), drifts down in a tight parallel channel to `₹1,560`, and breaks out above the upper flag rail at `₹1,585`.
   - Stop below flag low `= ₹1,555` (`Risk = ₹30`), Conservative Target `= 1,560 + 200 = ₹1,760` (`Reward = ₹175`, `5.83R`), Aggressive Target `= 1,585 + 200 = ₹1,785` (`Reward = ₹200`, `6.67R`).

```python
from decimal import Decimal, ROUND_HALF_UP


def head_and_shoulders_plan(
    head: Decimal, neckline: Decimal, right_shoulder: Decimal, stop_buffer: Decimal
) -> dict[str, Decimal]:
    height = head - neckline
    target = neckline - height
    stop = right_shoulder + stop_buffer
    risk = stop - neckline
    reward = neckline - target
    rr = (reward / risk).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {"height": height, "target": target, "stop": stop, "risk": risk, "rr": rr}


def bull_flag_plan(
    pole_low: Decimal, pole_high: Decimal, flag_low: Decimal, breakout: Decimal, stop_buffer: Decimal
) -> dict[str, Decimal]:
    pole = pole_high - pole_low
    cons_target = flag_low + pole
    aggr_target = breakout + pole
    stop = flag_low - stop_buffer
    risk = breakout - stop
    rr_cons = ((cons_target - breakout) / risk).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {
        "pole": pole,
        "conservative_target": cons_target,
        "aggressive_target": aggr_target,
        "stop": stop,
        "rr_conservative": rr_cons,
    }


print("TATASTEEL H&S :", head_and_shoulders_plan(Decimal("180"), Decimal("156"), Decimal("170"), Decimal("1")))
print("INFY Bull Flag:", bull_flag_plan(Decimal("1420"), Decimal("1620"), Decimal("1560"), Decimal("1585"), Decimal("5")))
```

**Output:**

```text
TATASTEEL H&S : {'height': Decimal('24'), 'target': Decimal('132'), 'stop': Decimal('171'), 'risk': Decimal('15'), 'rr': Decimal('1.60')}
INFY Bull Flag: {'pole': Decimal('200'), 'conservative_target': Decimal('1760'), 'aggressive_target': Decimal('1785'), 'stop': Decimal('1555'), 'rr_conservative': Decimal('5.83')}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "Shorting the Right Shoulder before the Neckline breaks."** Until price *closes* below the neckline, a "Head & Shoulders" is just an uptrend pausing at support! Anticipating unconfirmed tops is the fastest way to get steamrolled by a failed pattern (which often rockets higher as trapped shorts scramble to cover).
- **Myth 2: "Symmetrical Triangles always continue the prior trend."** While they lean toward continuation (~55–60%), symmetrical triangles are **coiled volatility springs** that can break *either* way. Never guess the direction inside the apex—trade the confirmed breakout with volume.
- **Myth 3: "Rising Wedges are bullish because price is making higher highs."** In a Rising Wedge, both trendlines slope upward, but the lower line is steeper—meaning each new high travels *less* distance than the last (momentum dying). Rising wedges after a long rally break **downward** far more often than upward.

---

## 2. Gap Analysis: Overnight Institutional Order Imbalance

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a sneaker store closes at 3:30 PM with shoes selling for ₹5,000. Overnight, a superstar wins the World Cup wearing those exact shoes. At 9:00 AM the next morning, 10,000 people line up outside willing to pay ₹5,400—and nobody is willing to sell for ₹5,000 anymore. The first trade prints at ₹5,400, leaving an empty white space from ₹5,000 to ₹5,400 on the chart. That empty space is a **Gap**: zero trades occurred because overnight news violently shifted the supply-demand clearing price.

Not all gaps mean the same thing. There are **four distinct species**:
1. **Common (Area) Gap:** Happens inside a boring sideways range on light volume (e.g., ex-dividend adjustment or quiet global cues). Usually fills within days.
2. **Breakaway Gap:** Blasts *out* of a multi-week consolidation or major S/R zone on massive volume (`>= 2×` average). Signals genuine institutional re-pricing—often stays **unfilled** for months!
3. **Runaway (Measuring) Gap:** Appears mid-trend as momentum accelerates and late institutions chase. Historically occurs near the **midpoint** of the move, letting you project the remaining distance.
4. **Exhaustion Gap:** Appears after a long, parabolic move on climactic volume—the final wave of retail FOMO buying into institutional distribution. Quickly reverses and closes back inside the gap (**Island Reversal** if followed by an opposing gap).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Full Up-Gap    : Today_Low  > Yesterday_High    (strict price void)
Partial Up-Gap : Today_Open > Yesterday_Close   (intraday overlap possible)

Gap Size (%)   = ((Today_Open - Yesterday_Close) / Yesterday_Close) * 100

Runaway Gap Measured Projection:
  Distance_So_Far = Gap_Midpoint - Trend_Origin
  Projected_Peak  = Gap_Midpoint + Distance_So_Far
```

Concrete example:
- **Breakaway Gap:** Consolidation ceiling = `₹500`, Yesterday Close = `₹498`. Today opens at `₹516` (`+3.61%`), dips only to `₹512` (leaving a `₹14` unfilled void above `₹498`), and closes at `₹528` on `3.2×` 20-day average volume.
- **Runaway Gap:** Rally began at `₹400`. A mid-trend runaway gap occurs centered at `₹480` (`+₹80` traveled) -> Measuring target `= 480 + 80 = ₹560`.

```python
from decimal import Decimal, ROUND_HALF_UP


def classify_up_gap(
    prev_close: Decimal,
    prev_high: Decimal,
    open_p: Decimal,
    low_p: Decimal,
    close_p: Decimal,
    resistance: Decimal,
    vol_ratio: Decimal,
    prior_rally_pct: Decimal,
) -> dict[str, object]:
    gap_pct = (((open_p - prev_close) / prev_close) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    unfilled = low_p > prev_high

    if open_p > resistance and prev_close <= resistance and vol_ratio >= Decimal("2.0") and close_p >= open_p:
        kind = "BREAKAWAY_GAP"
    elif prior_rally_pct >= Decimal("35") and vol_ratio >= Decimal("2.5") and close_p < open_p:
        kind = "EXHAUSTION_GAP_WARNING"
    elif unfilled and vol_ratio >= Decimal("1.5") and prior_rally_pct >= Decimal("15"):
        kind = "RUNAWAY_MEASURING_GAP"
    else:
        kind = "COMMON_GAP"

    return {"gap_pct": gap_pct, "unfilled": unfilled, "classification": kind}


print(
    classify_up_gap(
        prev_close=Decimal("498"),
        prev_high=Decimal("500"),
        open_p=Decimal("516"),
        low_p=Decimal("512"),
        close_p=Decimal("528"),
        resistance=Decimal("500"),
        vol_ratio=Decimal("3.2"),
        prior_rally_pct=Decimal("4"),
    )
)
```

**Output:**

```text
{'gap_pct': Decimal('3.61'), 'unfilled': True, 'classification': 'BREAKAWAY_GAP'}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "All gaps must fill!"** This cliché has bankrupted countless short-sellers. *Common* gaps usually fill; *Breakaway* gaps driven by structural earnings surprises or regulatory wins frequently **never fill**—and shorting a Breakaway Gap on 3× volume means stepping in front of institutional accumulation.
- **Edge Case — Corporate Action Gaps:** Splits, bonuses, and large special dividends create artificial gaps on unadjusted charts. Always verify data is **corporate-action adjusted** before calling a gap "exhaustion" or "breakaway."

---

## 3. Volume, OBV, F&O Open Interest & Market Breadth

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

If **price** is the speed of a car, **volume** is the gas pedal. A car coasting uphill at 60 km/h with no gas (falling volume) is about to roll backward; a car accelerating uphill with the pedal floored (expanding volume) has real power behind it.

Joe Granville invented **On-Balance Volume (OBV)** as a running tally of fuel: on every up-close day, add the whole day's volume to the tank; on every down-close day, subtract it. If price is flat inside a range while OBV quietly climbs to new highs, big players are accumulating shares without spiking the price yet.

In Indian markets (NSE F&O), we get an extra x-ray lens that cash equities lack: **Open Interest (OI)**—the total number of *active, unclosed* futures/options contracts. Unlike volume (which counts every round-trip flip), OI rises *only* when a brand-new buyer and brand-new seller open a fresh contract, and falls when existing holders close out. Combining Price direction with OI direction produces the **4-Quadrant F&O Matrix**:
- **Price UP + OI UP -> Long Build-up** (fresh bulls paying up aggressively—strongest bullish fuel).
- **Price DOWN + OI UP -> Short Build-up** (fresh bears pressing shorts—strongest bearish fuel).
- **Price DOWN + OI DOWN -> Long Unwinding** (tired longs booking profits or stopping out—moderate pullback).
- **Price UP + OI DOWN -> Short Covering** (trapped bears buying back to exit—fast, violent, but *fragile* unless fresh Long Build-up follows).

Finally, **Market Breadth** asks: *Are the soldiers marching with the generals?* The **Advance-Decline (A-D) Line** sums `(Advancing Stocks - Declining Stocks)` every day, and **% of Stocks Above 200-DMA** tracks structural participation. When Nifty 50 hits a fresh all-time high while the A-D line falls and % above 200-DMA drops from 74% to 52%, only a handful of mega-caps are holding up the index—classic late-cycle fragility.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
On-Balance Volume (OBV):
  If Close_t > Close_{t-1}:  OBV_t = OBV_{t-1} + Volume_t
  If Close_t < Close_{t-1}:  OBV_t = OBV_{t-1} - Volume_t
  If Close_t == Close_{t-1}: OBV_t = OBV_{t-1}

Advance-Decline Line:
  AD_t = AD_{t-1} + (Advancers_t - Decliners_t)

F&O 4-Quadrant Price-OI Matrix:
  dPrice > 0, dOI > 0  ==>  LONG_BUILDUP    (Bullish)
  dPrice < 0, dOI > 0  ==>  SHORT_BUILDUP   (Bearish)
  dPrice < 0, dOI < 0  ==>  LONG_UNWINDING  (Weakness / Profit-taking)
  dPrice > 0, dOI < 0  ==>  SHORT_COVERING  (Squeeze / Fragile rally)
```

Let's compute OBV across 5 sessions and classify an NSE BankNifty futures session:

```python
from decimal import Decimal


def compute_obv(closes: list[Decimal], volumes: list[Decimal]) -> list[Decimal]:
    obv = [Decimal("0")]
    for i in range(1, len(closes)):
        if closes[i] > closes[i - 1]:
            obv.append(obv[-1] + volumes[i])
        elif closes[i] < closes[i - 1]:
            obv.append(obv[-1] - volumes[i])
        else:
            obv.append(obv[-1])
    return obv


def fno_oi_quadrant(prev_price: Decimal, price: Decimal, prev_oi: Decimal, oi: Decimal) -> str:
    dp = price - prev_price
    doi = oi - prev_oi
    if dp > 0 and doi > 0:
        return "LONG_BUILDUP"
    if dp < 0 and doi > 0:
        return "SHORT_BUILDUP"
    if dp < 0 and doi < 0:
        return "LONG_UNWINDING"
    if dp > 0 and doi < 0:
        return "SHORT_COVERING"
    return "NEUTRAL"


closes = [Decimal("100"), Decimal("103"), Decimal("101"), Decimal("105"), Decimal("105")]
vols = [Decimal("1000000"), Decimal("1500000"), Decimal("600000"), Decimal("2100000"), Decimal("800000")]
print("OBV series:", compute_obv(closes, vols))
print("F&O state :", fno_oi_quadrant(Decimal("51200"), Decimal("51850"), Decimal("2800000"), Decimal("2550000")))
```

**Output:**

```text
OBV series: [Decimal('0'), Decimal('1500000'), Decimal('900000'), Decimal('3000000'), Decimal('3000000')]
F&O state : SHORT_COVERING
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "High OI + rising price guarantees the rally will continue forever."** Remember every futures contract has both a buyer and a seller! At extreme late-cycle euphoria, massive retail leveraged long build-up can sit on the opposite side of disciplined institutional hedgers—setting up a violent **Long Unwinding cascade** when support cracks.
- **Myth 2: "Falling OI on expiry week means bearish unwinding."** During the final 3 days of monthly NSE expiry, traders roll positions from the near-month contract into the next-month contract, causing near-month OI to collapse mechanically. Always sum **Combined OI** across near + next expiry during rollover week!
- **Edge Case — OBV Binary Cliff:** Because OBV assigns 100% of a day's volume as positive even if price closed up by just `₹0.05` off the day's lows, a single churning distribution day can distort OBV. Pair OBV with close-location context (where Close sits inside `[Low, High]`).

---

## 4. Sentiment Gauges, Market Cycles & Auction Profile Preview

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a small boat carrying 100 passengers. If 95 passengers crowd onto the left side shouting *"The left side is going up!"*, the boat is actually about to **tip over**—because almost nobody is left to move onto the left side, and the tiniest wave sends everyone scrambling back to the right. That is **Contrarian Sentiment Analysis**.

Two workhorse Indian sentiment gauges:
- **Put-Call Ratio (PCR = Put OI / Call OI):** In NSE index options, institutions are primarily *option writers* (sellers). When everyone is terrified and buying puts (or institutions aggressively sell puts expecting support), PCR spikes toward `1.4–1.6` (often near overbought/extended or reversal zones depending on whether you measure volume vs. OI). When greed peaks and traders pile into calls while ignoring downside hedges, PCR drops below `0.6–0.7`—meaning the boat is dangerously tilted.
- **India VIX (the "Fear Gauge"):** Measures the market's annualized expected 30-day volatility implied by Nifty 50 options. Calm bull markets hover near `10–15`; panics spike past `25–35`. High VIX isn't "bearish forever"—extreme VIX spikes historically cluster right around major **capitulation bottoms**.

Markets also breathe in **Cycles**—rhythms driven by earnings calendars, fiscal year-end flows (March tax-loss selling in India), monsoon/festive demand, and credit cycles. Classic cycle pioneers like **Samuel Benner** (1875 agricultural/panic cycle chart) and **Edward Dewey** (Foundation for the Study of Cycles) mapped repeating boom-bust periodicities, though modern quants treat cycles strictly as **probabilistic timing windows**, never deterministic calendars.

Finally, **Market Profile** (developed by J. Peter Steidlmayer at the CBOT) flips a chart on its side to show a **price-by-volume histogram**:
- **Point of Control (POC):** the single price where the most trading occurred (fairest value).
- **Value Area (VA):** the price range containing roughly **68.2% (~70%)** of the session's activity (one standard deviation around fair value). Price trading *inside* the Value Area tends to rotate mean-revertingly; price breaking *outside* the Value Area on strong volume signals an **imbalance / trend day**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Put-Call Ratio (OI):
  PCR_OI = Total_Put_OI / Total_Call_OI

India VIX Implied 1-Sigma Moves (annualized VIX in %):
  Daily   1-sigma (%) = VIX / sqrt(252)   (approx VIX / 15.8745)
  Monthly 1-sigma (%) = VIX / sqrt(12)    (approx VIX / 3.4641)
```

Concrete NSE check:
- Total Nifty Put OI = `18,400,000`, Total Call OI = `13,600,000` -> `PCR_OI = 1.35`.
- Nifty 50 Spot = `24,000`, India VIX = `15.87%`:
  - Implied 1-day 1-sigma move = `15.87 / 15.8745 = 1.00%` (`±240 pts`).
  - Implied 30-day 1-sigma move = `15.87 / 3.4641 = 4.58%` (`±1,099 pts`).

```python
from decimal import Decimal, ROUND_HALF_UP


def sentiment_snapshot(
    put_oi: Decimal, call_oi: Decimal, vix_pct: Decimal, spot: Decimal
) -> dict[str, Decimal]:
    pcr = (put_oi / call_oi).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    sqrt_252 = Decimal("252").sqrt()
    sqrt_12 = Decimal("12").sqrt()

    daily_pct = (vix_pct / sqrt_252).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    monthly_pct = (vix_pct / sqrt_12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    daily_pts = (spot * daily_pct / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    monthly_pts = (spot * monthly_pct / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "pcr_oi": pcr,
        "daily_1sigma_pct": daily_pct,
        "daily_1sigma_pts": daily_pts,
        "monthly_1sigma_pct": monthly_pct,
        "monthly_1sigma_pts": monthly_pts,
    }


print(sentiment_snapshot(Decimal("18400000"), Decimal("13600000"), Decimal("15.87"), Decimal("24000")))
```

**Output:**

```text
{'pcr_oi': Decimal('1.35'), 'daily_1sigma_pct': Decimal('1.00'), 'daily_1sigma_pts': Decimal('240.00'), 'monthly_1sigma_pct': Decimal('4.58'), 'monthly_1sigma_pts': Decimal('1099.20')}
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "PCR hit 1.50, so short immediately!"** In strong liquidity-driven bull markets, extreme optimism can stay extreme for weeks while shorts get vaporized. Sentiment extremes are **conditions, never standalone triggers**—always wait for a price-structure break (BoS) before taking a contrarian trade.
- **Myth 2: "VIX is low (11), so the market is safe."** Low VIX signals *complacency* and cheap insurance, not guaranteed safety. Many of history's sharpest crashes started from low-VIX regimes when an exogenous shock forced volatility-targeting funds to de-lever simultaneously.
- **Myth 3: "The Benner Cycle predicts exact crash years."** Fixed multi-decade cycle charts suffer severely from **data-mining and phase drift**. Treat cycle dates as reminders to tighten risk review, never as mechanical trade signals.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and teach these four concepts out loud:

1. **Measured Move Mechanics:** Why does the vertical height of a Head & Shoulders pattern or Bull Flag give a reasonable first price target—and where is the *exact* invalidation point if the pattern fails?
2. **Gap Forensics:** How do you distinguish a Breakaway Gap you should *buy* from an Exhaustion Gap you should *fade*?
3. **Short Covering vs. Long Build-up:** Nifty jumps +300 points today, but futures Open Interest drops 9%. Why should a disciplined trader be cautious about chasing that rally?
4. **VIX Translation:** If India VIX jumps from 12 to 24, what just happened to your expected daily price swing in points—and how should that affect your stop-loss width and position size?

### Pattern, Volume & Sentiment Confirmation Funnel

```text
   [ Classical Pattern / Gap Forms ]
     (Exact Trigger + Invalidation)
                   |
                   v
    [ Volume & OBV Confirmation? ]
    (Breakout Vol >= 1.5x-2.0x Avg)
          /                  \
       NO                      YES
       |                        |
   Skip / Wait           [ F&O OI & Breadth Check ]
   (High Fakeout Risk)   (Long Build-up + Healthy A-D)
                                |
                                v
                  [ Sentiment & VIX Regime Check ]
                  (Size position to 1-sigma VIX move)
                                |
                                v
                  [ Execute with Hard Stop & Target ]
```

---

## Tantra Verification Lab

### Lab Goal
Build a zero-float **Gap, OBV & Breakout Volume Analyzer** over Tantra's `synthetic_bars` and `Donchian(20)` channel to verify how volume-confirmed breakouts behave relative to unconfirmed drifts.

### Verification Script

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.indicators import Donchian, SMA
from tantra_examples import SampleInstruments, trending_bars

inst = SampleInstruments.nifty()
bars = trending_bars(inst, count=60)

donchian = Donchian(period=20)
vol_sma = SMA(20)

obv = Decimal("0")
prev_close: Decimal | None = None
vol_confirmed_breakouts = 0
gaps_detected = 0

for bar in bars:
    o = Decimal(str(bar.open))
    h = Decimal(str(bar.high))
    l = Decimal(str(bar.low))
    c = Decimal(str(bar.close))
    v = Decimal(str(bar.volume))

    # Track OBV
    if prev_close is not None:
        if c > prev_close:
            obv += v
        elif c < prev_close:
            obv -= v
        gap_pct = abs(o - prev_close) / prev_close * Decimal("100")
        if gap_pct >= Decimal("0.50"):
            gaps_detected += 1

    # Check breakout against prior 20-bar Donchian high before updating
    prev_ch = donchian.value()
    avg_vol = vol_sma.add(v)
    if prev_ch is not None and avg_vol is not None and avg_vol > Decimal("0"):
        upper = prev_ch.upper if hasattr(prev_ch, "upper") else prev_ch[0]
        if c > upper and v >= Decimal("1.2") * avg_vol:
            vol_confirmed_breakouts += 1

    donchian.update(h, l)
    prev_close = c

print(f"Instrument                : {inst}")
print(f"Bars processed            : {len(bars)}")
print(f"Final OBV                 : {obv.quantize(Decimal('1'), rounding=ROUND_HALF_UP)}")
print(f"Gaps (>= 0.50% open jump) : {gaps_detected}")
print(f"Vol-confirmed breakouts   : {vol_confirmed_breakouts}")
```

### Expected Output
- Clean `Decimal`-only computation across 60 trending bars with zero warm-up exceptions.
- Positive net `OBV` aligned with the upward trend, plus an exact count of volume-confirmed Donchian channel breakouts (also see `tantra-examples/examples/07_turtle_breakout_backtest.py` for full breakout backtesting).

### Perturbation Challenge
Modify the volume threshold from `1.2 * avg_vol` to `2.0 * avg_vol` and test on both `trending_bars` and `synthetic_bars`. Track how stricter volume filtering cuts false signals in sideways noise while potentially skipping slow-grinding institutional breakouts.

### Hand-in Checklist
- [ ] Zero floating-point math anywhere in OBV, gap %, or volume ratio calculations.
- [ ] Prior-bar Donchian upper channel checked *before* updating with current bar (zero lookahead bias).
- [ ] Reviewed `tantra-examples/examples/07_turtle_breakout_backtest.py`.

---

## Practice Problems

1. **Double Bottom Measured Move:** A stock forms a Double Bottom with two lows at `₹620` separated by an interim peak (neckline) at `₹695`. Price closes decisively above `₹695` on 2.4× average volume. Calculate the measured-move target and suggest a logical invalidation stop.
2. **Runaway Gap Projection:** A chemical stock breaks out of a base at `₹800`. Halfway up its rally, it prints an unfilled high-volume Runaway Gap centered at `₹960`. What is the classical measuring-gap target?
3. **F&O 4-Quadrant Diagnosis:** Over three days, RELIANCE Futures moves as follows:
   - Day 1: Price `-2.4%`, OI `+11.5%`
   - Day 2: Price `-1.8%`, OI `-8.2%`
   - Day 3: Price `+2.1%`, OI `-12.0%`
   Label each day using the 4-Quadrant matrix and narrate what happened to positioning.
4. **Breadth Divergence:** Over 4 weeks, Nifty 50 rises from `23,800` to `24,900` (+4.6%), while the Nifty 500 Advance-Decline Line drops from `+1,450` to `+820` and `% of stocks above 200-DMA` falls from `71%` to `49%`. What structural risk is building beneath the surface?
5. **India VIX Risk Translation:** India VIX spikes to `23.81%` while Nifty 50 trades at `22,500`. Estimate the implied 1-day 1-sigma move (in % and points) and the 30-day 1-sigma range.

### Solutions

1. Pattern Height `= 695 - 620 = ₹75`. Measured Target `= 695 + 75 = ₹770`. Logical invalidation: a closing break back below the neckline breakout zone (e.g., `₹680` for tight swing control, or below the recent higher low inside the right bottom).
2. Distance traveled `= 960 - 800 = ₹160`. Measuring-gap projection `= 960 + 160 = ₹1,120`.
3. Day 1: **Short Build-up** (aggressive fresh shorting). Day 2: **Long Unwinding** (trapped longs capitulating/exiting). Day 3: **Short Covering** (bears locking in profits by buying back—watch whether Day 4 brings *Long Build-up* before trusting a new uptrend).
4. **Negative Breadth Divergence** (narrowing leadership). Only a few index heavyweights are dragging Nifty 50 higher while the broader market is already in correction—raising vulnerability to a sharp index air-pocket if the leaders stumble.
5. `Daily 1-sigma = 23.81 / 15.8745 = 1.50%` (`±337.50 pts`). `Monthly 1-sigma = 23.81 / 3.4641 = 6.87%` (`±1,546 pts`, implied range roughly `20,954` to `24,046`).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. Which pattern is classically a *bearish reversal* pattern? | Bull Flag | Cup and Handle | Head & Shoulders Top | Ascending Triangle | **C** |
| 2. A Head & Shoulders Top has Head = ₹500 and Neckline = ₹440. What is its measured-move target upon breakdown? | ₹410 | ₹380 | ₹360 | ₹440 | **B** |
| 3. Which gap bursts out of a consolidation range on `>= 2×` volume and frequently stays unfilled? | Common Gap | Breakaway Gap | Exhaustion Gap | Dividend Gap | **B** |
| 4. In NSE F&O, Price UP + Open Interest DOWN indicates: | Long Build-up | Short Build-up | Long Unwinding | Short Covering | **D** |
| 5. If price trades sideways in a tight range while OBV climbs steadily to new highs, it suggests: | Silent accumulation | Exhaustion selling | Zero institutional interest | Imminent dividend cut | **A** |
| 6. What does India VIX of `15.87%` imply for a 1-day 1-standard-deviation move in Nifty 50? | ~0.25% | ~1.00% | ~4.58% | ~15.87% | **B** |
| 7. In Market Profile, what percentage of session activity is captured inside the Value Area? | ~25% | ~50% | ~68%–70% | ~95% | **C** |
| 8. Why should contrarian sentiment extremes (extreme PCR or VIX) NOT be traded blindly without price confirmation? | Sentiment data is delayed by a month | Crowds can stay irrational and trends can extend far beyond initial extremes | VIX only applies to bonds | PCR ignores options | **B** |

---

## Glossary

- **Advance-Decline (A-D) Line:** A cumulative breadth indicator that adds `(Advancing Stocks - Declining Stocks)` each session to measure broad market participation.
- **Breakaway Gap:** A high-volume overnight price void that launches price out of a consolidation base, marking a structural regime shift.
- **Continuation Pattern:** A temporary pause or consolidation (Flag, Pennant, Triangle) after which the prior trend typically resumes.
- **Exhaustion Gap:** A climactic late-trend gap on heavy volume that swiftly reverses, trapping late FOMO entrants.
- **Measured Move:** A classical target projection equal to the height of a reversal pattern (or flagpole) added to or subtracted from the breakout point.
- **On-Balance Volume (OBV):** A running cumulative volume total that adds volume on up-close days and subtracts volume on down-close days to track accumulation/distribution.
- **Open Interest (OI):** Total number of active, unsettled derivatives contracts; combined with price direction to classify build-up vs. unwinding.
- **Point of Control (POC):** In Market Profile, the price level with the highest traded volume or time-price opportunities (TPOs) during a session.
- **Put-Call Ratio (PCR):** Ratio of Put OI (or volume) to Call OI (or volume), used to gauge hedging demand and contrarian sentiment extremes.
- **Value Area (VA):** The Market Profile price band capturing roughly one standard deviation (~68%–70%) of a session's trading activity around the POC.

---

**Next:** [4.3 — The Mathematics Behind Technical Indicators & System Design](03-indicators-math.md)
