# 6.1 — ITPM Foundations: Retail Traps vs. Institutional Edge & Expectancy

> **Part VI:** Institutional Trading Process & Long-Short Execution (ITPM Core)
> **Focus:** Structural market incentives, time-horizon alpha, expectancy math, and risk-first execution
> **PLO:** Diagnose retail structural failure modes and engineer positive-expectancy, asymmetric multi-month trade plans
> **Prerequisites:** [2.4 — Cross-Asset Intermarket Transmission & The Four Macro Regimes](../p2-macro/04-cross-asset-regimes.md), [3.1 — The Three Financial Statements, Annual Reports & Forensic Red Flags](../p3-fundamentals/01-financial-statements.md), [5.1 — Probability, Return Distributions, Skewness, Kurtosis & Fat Tails](../p5-quant/01-probability-distributions-tails.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. **Explain the structural conflict of interest** in retail brokerage, education, and short-term churn that causes 90%+ of retail accounts to bleed capital over time.
2. **Quantify time horizon as a statistical edge** using signal-to-noise scaling (`SNR(T) = SNR_1 × sqrt(T)`) to see why institutional desks target 1-to-3+ month macro-fundamental cycles instead of 5-minute charts.
3. **Derive and audit trading expectancy** (`E = p × AvgWin - (1 - p) × AvgLoss`) and explain why slugging ratio (payoff asymmetry) matters far more than win rate.
4. **Apply risk-first trade framing** by defining fundamental invalidation and exact `1R` capital risk *before* computing position size or upside targets.
5. **Implement a Decimal-exact expectancy and friction-drag simulator** in Python to stress-test trade processes before risking live capital.

---

## 1. The Structural Conflict in Retail Trading

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine two fishing boats on the same ocean.

The first boat is sold a shiny "turbo fishing rod" by the harbor shopkeeper. The shopkeeper makes money *every single time* the fisherman casts a line — whether he catches a fish or not. So the shopkeeper tells him: *"Real pros cast 500 times a day! Buy leverage to cast five rods at once!"* Meanwhile, underneath the pier sit robotic industrial trawlers (High-Frequency Trading firms with microwave towers and co-located servers) that scoop up every minnow in 50 microseconds. The fisherman burns his fuel, pays 500 casting fees, and goes home broke.

The second boat sails ten miles offshore to where the big seasonal currents carry tuna over one to three months. The robotic trawlers near the pier cannot chase slow seasonal migrations because their business model requires closing flat every millisecond. The offshore captain casts only 15 to 20 carefully researched lines a year, pays tiny total fees, and catches fish big enough to pay for the entire voyage.

That is the difference between **retail trading** and **institutional trading** (the core premise of the Institute of Trading and Portfolio Management, or ITPM). Retail traders do not lose because they lack intelligence; they lose because they are incentivized into a **negative-sum frequency trap** where every intermediary — discount broker, signal seller, option-buying influencer, and HFT market maker — profits from their turnover.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Every round-trip trade incurs **all-in friction** `c` (brokerage, Securities Transaction Tax / STT, exchange turnover charges, GST, stamp duty, and bid-ask slippage). If a trader turns over `N` full-capital round trips per year, the **annualized friction hurdle** is:

```text
Annual_Friction_Drag = N × c_round_trip
Required_Gross_Alpha = Annual_Friction_Drag   (just to break even!)
```

In Indian cash/F&O markets, a realistic all-in round-trip friction including slippage for an active retail account is `c = 0.25%` (`25 bps`). Compare two traders operating on `₹10,00,000` capital:
- **Retail Intraday Churner**: `N = 200` round trips/year -> `200 × 0.25% = 50.00%` (`₹5,00,000`) friction drag! You must generate `+50%` raw edge just to finish the year at `₹0` profit.
- **Institutional Swing/Position Desk**: `N = 18` round trips/year (1–3 month holding horizon) -> `18 × 0.25% = 4.50%` (`₹45,000`) friction drag.

```python
from decimal import Decimal, ROUND_HALF_UP

def annual_friction_drag(
    capital: Decimal,
    round_trips_per_year: int,
    cost_per_round_trip: Decimal,
) -> tuple[Decimal, Decimal]:
    """Return (drag_pct, drag_rupees) using exact Decimal arithmetic."""
    drag_pct = Decimal(round_trips_per_year) * cost_per_round_trip
    drag_rupees = (capital * drag_pct).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return drag_pct, drag_rupees

capital = Decimal("1000000")
cost = Decimal("0.0025")  # 25 bps all-in round trip

retail_pct, retail_inr = annual_friction_drag(capital, 200, cost)
inst_pct, inst_inr = annual_friction_drag(capital, 18, cost)

print(f"Retail (200 turns):        {retail_pct * Decimal('100'):.2f}% | ₹{retail_inr:,.2f}")
print(f"Institutional (18 turns):  {inst_pct * Decimal('100'):.2f}% | ₹{inst_inr:,.2f}")
```

Output:
```text
Retail (200 turns):        50.00% | ₹500,000.00
Institutional (18 turns):  4.50% | ₹45,000.00
```

SEBI's own multi-year empirical studies of Indian individual F&O traders confirmed this exact structural law: roughly **9 out of 10 individual F&O traders lost money**, and transaction costs alone ate an enormous fraction of gross losses.

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Myth 1: "Zero brokerage means zero friction."**
  *Reality:* In India, statutory taxes (STT, exchange fees, SEBI charges, stamp duty) plus bid-ask spread and market impact dwarf flat `₹20` brokerage. On illiquid mid-caps or far-OTM weekly options, crossing the spread alone costs 30–150 bps per round trip.
- **Myth 2: "Leverage magnifies my edge faster."**
  *Reality:* Leverage magnifies *both* friction and variance. If you run `5×` intraday leverage on `200` turns, your friction drag is `5 × 50% = 250%` of equity per year — mathematically guaranteed ruin.
- **Myth 3: "HFTs do not affect me because I trade 5-minute candles."**
  *Reality:* Market-making and short-horizon stat-arb desks dominate order-flow toxicity from milliseconds out to several hours. Your stop clusters at obvious 5-minute support levels are literally their liquidity inventory.

---

## 2. Time Horizon as an Institutional Edge

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you want to know whether a child is growing taller. If you measure her height every 5 minutes, your tape measure will say `+1 mm`, `-2 mm`, `+0.5 mm` because she slouched, stood on tiptoes, or took a deep breath. That is **noise**. If you measure her once every three months, her posture jitter is still only `±2 mm`, while her real growth is `+20 mm`. The signal finally crushes the noise.

Stock prices work the exact same way. Over 5 minutes or 1 day, price movement is 95%+ random order-flow noise (an index fund rebalancing, a retail stop hunt, a random tweet). Over 1 to 3 months, earnings revisions, central-bank liquidity cycles, margin inflections, and institutional allocation flows compound linearly while random daily noise only grows by the square root of time.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Model an asset's return over horizon `T` trading days as a drift (fundamental alpha `mu_d` per day) plus random noise (daily volatility `sigma_d`):

```text
Expected Signal over T days :  Signal(T) = mu_d × T
Expected Noise  over T days :  Noise(T)  = sigma_d × sqrt(T)

Signal-to-Noise Ratio       :  SNR(T)    = Signal(T) / Noise(T)
                                         = (mu_d / sigma_d) × sqrt(T)
                                         = SNR_1 × sqrt(T)
```

Suppose a well-researched equity thesis carries genuine daily alpha of `mu_d = 0.08%` (`~20%` annualized) with daily volatility `sigma_d = 1.60%` (`~25.4%` annualized):

```python
from decimal import Decimal, ROUND_HALF_UP

mu_d = Decimal("0.0008")
sigma_d = Decimal("0.0160")
snr_1 = mu_d / sigma_d  # 0.0500

horizons = [
    ("1 Day", 1),
    ("1 Week (5d)", 5),
    ("1 Month (21d)", 21),
    ("1 Quarter (63d)", 63),
    ("1 Year (252d)", 252),
]

for label, days in horizons:
    t = Decimal(days)
    snr_t = (snr_1 * t.sqrt()).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    exp_ret = (mu_d * t * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    exp_vol = (sigma_d * t.sqrt() * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    print(f"{label:<16} | Signal: +{exp_ret:>5}% | Noise: ±{exp_vol:>5}% | SNR: {snr_t}")
```

Output:
```text
1 Day            | Signal: + 0.08% | Noise: ± 1.60% | SNR: 0.0500
1 Week (5d)      | Signal: + 0.40% | Noise: ± 3.58% | SNR: 0.1118
1 Month (21d)    | Signal: + 1.68% | Noise: ± 7.33% | SNR: 0.2291
1 Quarter (63d)  | Signal: + 5.04% | Noise: ±12.70% | SNR: 0.3969
1 Year (252d)    | Signal: +20.16% | Noise: ±25.40% | SNR: 0.7937
```

Look at that table: on a 1-day horizon, the noise (`1.60%`) is **20 times larger** than your fundamental edge (`0.08%`)! Stretching your holding period to a 1-to-3 month earnings cycle (`21` to `63` trading days) boosts your Signal-to-Noise Ratio by **4.6× to 7.9×** — *without changing your stock-picking skill at all!*

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Edge Case 1: Holding forever does not guarantee infinite SNR.**
  The `sqrt(T)` law assumes your fundamental thesis (`mu_d > 0`) stays alive. Macro regimes rotate every 2–6 quarters, and corporate moats decay. Stretching beyond your catalyst window turns a high-SNR trade into passive market-beta drift.
- **Edge Case 2: Career risk creates institutional mispricing in the 1–3 month sweet spot.**
  HFTs cannot hold overnight; mutual funds cannot go short and benchmark quarterly; corporate insiders are locked out around earnings. That leaves the **1-to-3 month macro-fundamental window** under-competed for disciplined long-short traders.

---

## 3. Expectancy & Payoff Asymmetry (Hit Rate vs. Slugging Ratio)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine two carnival coin-flip games:
- **Game A (The Institutional Sniper):** You lose 55% of the time, and when you lose, you pay `₹100`. You win only 45% of the time, but when you win, the booth hands you `₹250`. Would you play this game 100 times? Absolutely! Your losses cost `55 × ₹100 = ₹5,500`, your wins pay `45 × ₹250 = ₹11,250`, and you walk away with `+₹5,750`.
- **Game B (The Retail Ego Trap):** You win **80% of the time!** Every win pays `₹100` — it feels amazing, you post green screenshots on social media. But the 20% of the time you lose, you refuse to take a small stop, average down, and pay `₹500`. Over 100 plays: wins `80 × ₹100 = ₹8,000`, losses `20 × ₹500 = ₹10,000`. You lose `-₹2,000` despite being "right" 80% of the time!

Retail traders are obsessed with **Hit Rate** (ego: *"I want to be right"*). Institutional portfolio managers are obsessed with **Expectancy** and **Slugging Ratio** (math: *"How much do I make when I'm right divided by how much I lose when I'm wrong?"*).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Define:
- `p` = Hit Rate (probability of a winning trade)
- `q = 1 - p` = Loss Rate
- `AvgWin` = Average profit on winning trades
- `AvgLoss` = Average loss on losing trades (positive magnitude)
- `S = AvgWin / AvgLoss` = **Slugging Ratio** (also called Payoff Ratio or Risk-Reward realized)

```text
Expectancy (Rupees per trade):
    E   = p × AvgWin - (1 - p) × AvgLoss

Expectancy (in R-multiples, where 1R = AvgLoss):
    E_R = p × S - (1 - p)

Break-Even Hit Rate (set E_R = 0):
    p_BE = 1 / (1 + S)
```

Notice the power of `p_BE`:
- At `S = 3.0` (`3:1` payoff), you only need to win **25.0%** of your trades to break even!
- At `S = 2.5` (`2.5:1` payoff), break-even is **28.57%**.
- At `S = 0.2` (`1:5` tail-blowup profile, like naked short-option sellers without stops), you must win **83.33%** of the time just to avoid bleeding out!

```python
from decimal import Decimal, ROUND_HALF_UP

def evaluate_process(
    name: str,
    hit_rate: Decimal,
    avg_win: Decimal,
    avg_loss: Decimal,
    num_trades: int,
) -> None:
    loss_rate = Decimal("1") - hit_rate
    slugging = avg_win / avg_loss
    expectancy = hit_rate * avg_win - loss_rate * avg_loss
    e_r = hit_rate * slugging - loss_rate
    be_hit = Decimal("1") / (Decimal("1") + slugging)
    total_pnl = expectancy * Decimal(num_trades)

    q2 = Decimal("0.01")
    print(
        f"{name:<22} | Hit: {hit_rate*100:>5.1f}% | Slug: {slugging:.2f}:1 | "
        f"BE Hit: {be_hit*100:>5.2f}% | E/trade: ₹{expectancy.quantize(q2, ROUND_HALF_UP):>9,.2f} "
        f"({e_r:+.3f}R) | 40-trade PnL: ₹{total_pnl.quantize(q2, ROUND_HALF_UP):>10,.2f}"
    )

evaluate_process("Institutional A", Decimal("0.45"), Decimal("25000"), Decimal("10000"), 40)
evaluate_process("Retail High-Win B", Decimal("0.80"), Decimal("10000"), Decimal("50000"), 40)
```

Output:
```text
Institutional A        | Hit:  45.0% | Slug: 2.50:1 | BE Hit: 28.57% | E/trade: ₹ 5,750.00 (+0.575R) | 40-trade PnL: ₹230,000.00
Retail High-Win B      | Hit:  80.0% | Slug: 0.20:1 | BE Hit: 83.33% | E/trade: ₹-2,000.00 (-0.040R) | 40-trade PnL: ₹-80,000.00
```

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Myth: "Just set a tiny stop-loss and a huge target to manufacture a 5:1 slugging ratio!"**
  *Reality:* Hit rate `p` and Slugging Ratio `S` are **coupled**. If you place a stop inside 1 day of normal noise (`0.5 × ATR`), market jitter stops you out 90% of the time (`p = 0.10`), turning your fake `5:1` into `0.10 × 5 - 0.90 = -0.40R`! True asymmetry comes from *mispriced fundamental catalysts* + *disciplined volatility-calibrated stops*, never from arbitrary tight stops.
- **Edge Case: Sample-Size Mirage & Skewness.**
  A negatively skewed strategy (`80%+` win rate, rare `-5R` blowup) can look like a Sharpe-3.0 genius for 25 straight trades before one macro shock erases three years of profits. Always audit **worst-5% tail losses**, not just median trade outcome.

---

## 4. Process Over Prediction: Risk-First Framing

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Before a mountain climber takes a single step up a cliff, she checks her anchor bolts and rope length first — *"If my foot slips right here, exactly how many feet do I fall, and will the rope hold?"* She does **not** stare dreamily at the summit and climb without a rope because she is "90% sure she won't slip."

Retail traders enter trades upside-first: *"This stock could double! Let me put ₹5 lakhs in!"* When it drops 15%, they freeze because they never decided what proves them wrong. Institutional traders enter **risk-first**:
1. What **exact price or fundamental event invalidates** my thesis?
2. How many rupees (`1R`) am I willing to lose if invalidated?
3. Therefore, how many shares do I buy?
4. Does the catalyst-driven target offer at least `2.5R` to `3.0R`? If not, **pass!**

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Risk_Budget (1R)   = Equity × Risk_Pct_Per_Trade
Risk_Per_Share     = |Entry_Price - Invalidation_Stop|
Position_Shares    = floor( Risk_Budget / Risk_Per_Share )
Reward_Per_Share   = |Target_Price - Entry_Price|
Planned_RR_Ratio   = Reward_Per_Share / Risk_Per_Share
```

Worked example on an Indian mid-cap industrial long:
- Portfolio Equity = `₹20,00,000`, Risk budget = `1.0%` (`1R = ₹20,000`)
- Entry = `₹1,200`, Invalidation Stop = `₹1,120` (`Risk/share = ₹80`)
- Catalyst Target = `₹1,440` (`Reward/share = ₹240` -> `3.00:1` planned R/R)
- Shares = `floor(20,000 / 80) = 250` shares -> Notional = `₹3,00,000` (`15.0%` of equity)

```python
from decimal import Decimal, ROUND_DOWN

def risk_first_plan(
    equity: Decimal,
    risk_pct: Decimal,
    entry: Decimal,
    stop: Decimal,
    target: Decimal,
    min_rr: Decimal = Decimal("2.5"),
) -> dict[str, Decimal | int | bool]:
    risk_budget = equity * risk_pct
    risk_per_share = abs(entry - stop)
    reward_per_share = abs(target - entry)
    rr_ratio = reward_per_share / risk_per_share
    shares = int((risk_budget / risk_per_share).to_integral_value(rounding=ROUND_DOWN))
    notional = Decimal(shares) * entry
    approved = rr_ratio >= min_rr and shares > 0
    return {
        "risk_budget": risk_budget,
        "risk_per_share": risk_per_share,
        "rr_ratio": rr_ratio,
        "shares": shares,
        "notional": notional,
        "equity_weight_pct": (notional / equity) * Decimal("100"),
        "approved": approved,
    }

plan = risk_first_plan(
    equity=Decimal("2000000"),
    risk_pct=Decimal("0.01"),
    entry=Decimal("1200"),
    stop=Decimal("1120"),
    target=Decimal("1440"),
)
for k, v in plan.items():
    print(f"{k:<20}: {v}")
```

Output:
```text
risk_budget         : 20000.00
risk_per_share      : 80
rr_ratio            : 3
shares              : 250
notional            : 300000
equity_weight_pct   : 15.00
approved            : True
```

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Gap Risk (Overnight Earnings / Macro Shocks):** A stop at `₹1,120` does not guarantee execution at `₹1,120` if the company posts an accounting scandal after market close and opens at `₹980` (`-2.75R` actual loss instead of `-1.0R`). Institutional desks cap *both* `1R` stop risk AND maximum single-name notional weight (e.g., `10–15%` max notional) so a 30% gap cannot exceed `3–4.5%` of portfolio equity.
- **Outcome Bias vs. Process Quality:** A reckless trade that makes money is still a **bad decision**; a disciplined `3:1` trade that hits its `-1R` stop is a **good decision**. Judge trades by pre-trade process adherence, never by single-trade P&L.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close the book, grab a blank sheet, and teach these back in plain language without formulas first:

1. **The Structural Trap:** Explain to a friend who just opened a zero-brokerage F&O app why trading 10 times a day puts them on the wrong side of both transaction friction and HFT order-flow toxicity.
2. **The Horizon Curve:** Why does stretching a thesis from 1 day to 63 days improve Signal-to-Noise by nearly `8×` even if your daily forecasting skill stays completely unchanged?
3. **The Ego Paradox:** Prove using a 10-trade pencil example how a 45% hit-rate portfolio manager doubles an account while an 80% hit-rate trader blows up.
4. **Risk-First Architecture:** Sketch the exact four-question checklist an institutional PM answers *before* clicking buy or short.

### Causal Architecture: Retail Loop vs. Institutional ITPM Loop

```text
RETAIL CHURN LOOP (Negative Expectancy)
  [5-min Chart Noise] -> [Oversized Levered Bet] -> [No Stop / Tight Target]
          ^                                                    |
          +---- [Revenge Trade + Friction Drag] <---- [Rare -5R Tail Loss]

INSTITUTIONAL ITPM PROCESS (Positive Expectancy)
  [1-3 Mo Macro/Fundamental Mispricing] -> [Define Invalidation (1R)]
          |                                            |
          v                                            v
  [Check Asymmetry >= 2.5:1] -> [Size via Risk Budget] -> [Execute & Journal]
```

---

## Tantra Verification Lab

### Lab Goal
Build a reproducible, zero-float `decimal.Decimal` audit script that compares a high-churn retail profile against an institutional multi-month ITPM process over 60 trades, and inspect Tantra's declarative long-short reference architecture.

### Lab Code
Save and run locally, and also inspect the runnable reference strategy at `tantra-examples/examples/strategies/07_declarative_long_short.py`:

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.instrument import InstrumentId
from tantra.paper import PaperSession

def simulate_desk_expectancy(
    starting_equity: Decimal,
    risk_pct: Decimal,
    hit_rate: Decimal,
    slugging: Decimal,
    cost_bps_round_trip: Decimal,
    notional_multiple_of_risk: Decimal,
    trades: int,
) -> dict[str, Decimal]:
    """Compare net expectancy after round-trip friction using exact Decimal."""
    one_r = starting_equity * risk_pct
    avg_notional = one_r * notional_multiple_of_risk
    friction_per_trade = avg_notional * (cost_bps_round_trip / Decimal("10000"))

    gross_expectancy = hit_rate * (slugging * one_r) - (Decimal("1") - hit_rate) * one_r
    net_expectancy = gross_expectancy - friction_per_trade
    total_net_pnl = net_expectancy * Decimal(trades)
    ending_equity = starting_equity + total_net_pnl

    q2 = Decimal("0.01")
    return {
        "one_r": one_r.quantize(q2, ROUND_HALF_UP),
        "friction_per_trade": friction_per_trade.quantize(q2, ROUND_HALF_UP),
        "gross_exp": gross_expectancy.quantize(q2, ROUND_HALF_UP),
        "net_exp": net_expectancy.quantize(q2, ROUND_HALF_UP),
        "total_net_pnl": total_net_pnl.quantize(q2, ROUND_HALF_UP),
        "ending_equity": ending_equity.quantize(q2, ROUND_HALF_UP),
    }

# Verify Tantra paper session bootstrap with an NSE instrument identifier
inst = InstrumentId("NSE:RELIANCE")
session = PaperSession(initial_cash=Decimal("2000000"))

retail = simulate_desk_expectancy(
    starting_equity=Decimal("2000000"),
    risk_pct=Decimal("0.02"),              # 2% per trade (₹40,000)
    hit_rate=Decimal("0.75"),              # 75% win rate
    slugging=Decimal("0.30"),              # 0.30:1 slugging (quick profits, wide losses)
    cost_bps_round_trip=Decimal("30"),     # 30 bps churn cost
    notional_multiple_of_risk=Decimal("20"),
    trades=120,
)

institutional = simulate_desk_expectancy(
    starting_equity=Decimal("2000000"),
    risk_pct=Decimal("0.01"),              # 1% per trade (₹20,000)
    hit_rate=Decimal("0.45"),              # 45% win rate
    slugging=Decimal("2.50"),              # 2.50:1 slugging
    cost_bps_round_trip=Decimal("25"),     # 25 bps round trip
    notional_multiple_of_risk=Decimal("12"),
    trades=40,
)

print("Instrument:", inst, "| Paper Cash:", session.cash)
print("Retail Profile       :", retail)
print("Institutional Profile:", institutional)
```

### Expected Output
```text
Instrument: NSE:RELIANCE | Paper Cash: 2000000
Retail Profile       : {'one_r': Decimal('40000.00'), 'friction_per_trade': Decimal('2400.00'), 'gross_exp': Decimal('-1000.00'), 'net_exp': Decimal('-3400.00'), 'total_net_pnl': Decimal('-408000.00'), 'ending_equity': Decimal('1592000.00')}
Institutional Profile: {'one_r': Decimal('20000.00'), 'friction_per_trade': Decimal('600.00'), 'gross_exp': Decimal('11500.00'), 'net_exp': Decimal('10900.00'), 'total_net_pnl': Decimal('436000.00'), 'ending_equity': Decimal('2436000.00')}
```

### Perturbation Challenge
1. Raise the Institutional Profile's `cost_bps_round_trip` from `25` bps to `100` bps (simulating illiquid micro-cap slippage). How much of its `net_exp` survives?
2. Cut the Institutional Profile's `hit_rate` from `0.45` down to `0.35`. Is it still net-positive after friction? What hit rate makes it break even *after* `₹600` per-trade friction?

### Hand-in Checklist
- [ ] All money, hit rates, ratios, and P&L values use `decimal.Decimal` (zero floats).
- [ ] Computed break-even hit rate both before and after round-trip friction.
- [ ] Reviewed `tantra-examples/examples/strategies/07_declarative_long_short.py` to see how institutional books separate signal definition from risk and execution.

---

## Practice Problems

1. **Friction Hurdle:** A trader with `₹15,00,000` capital executes 300 round-trip trades per year at `1×` capital per trade with `0.20%` all-in round-trip friction. What annual gross return percentage is required solely to break even?
2. **Horizon SNR Scaling:** A strategy has daily expected return `0.06%` and daily volatility `1.80%`. Compute its Signal-to-Noise Ratio at `T = 1` day, `T = 16` days, and `T = 64` days.
3. **Expectancy Audit:** Strategy X has `p = 40%`, `AvgWin = ₹36,000`, `AvgLoss = ₹12,000`. Strategy Y has `p = 70%`, `AvgWin = ₹10,000`, `AvgLoss = ₹25,000`. Compute the slugging ratio, break-even hit rate, and rupee expectancy per trade for both.
4. **Risk-First Position Sizing:** With `₹50,00,000` equity and a `0.75%` risk budget per idea, you plan to short a stock at `₹840` with fundamental invalidation at `₹915` and a downside target of `₹615`. Compute `1R`, planned reward-to-risk ratio, maximum shares to short, and notional exposure as a percentage of equity.
5. **Gap Risk Stress:** In Problem 4, suppose the company receives a surprise takeover bid overnight and opens at `₹1,040`. What is your realized rupee loss and realized `R`-multiple loss? Why does this prove single-name notional caps are mandatory alongside stop-losses?

### Solutions

1. `Annual_Friction_Drag = 300 × 0.20% = 60.00%` (`₹9,00,000`). The trader must generate `+60.00%` gross return just to stay flat at `₹15,00,000`.
2. Daily `SNR_1 = 0.06% / 1.80% = 0.0333`.
   - At `T = 16`: `SNR_16 = 0.0333 × sqrt(16) = 0.0333 × 4 = 0.1333`.
   - At `T = 64`: `SNR_64 = 0.0333 × sqrt(64) = 0.0333 × 8 = 0.2667` (`8×` higher than daily).
3. - **Strategy X:** `Slugging = 36,000 / 12,000 = 3.00:1`; `p_BE = 1 / 4 = 25.00%`; `E = 0.40 × 36,000 - 0.60 × 12,000 = 14,400 - 7,200 = +₹7,200` per trade (`+0.60R`).
   - **Strategy Y:** `Slugging = 10,000 / 25,000 = 0.40:1`; `p_BE = 1 / 1.40 = 71.43%`; `E = 0.70 × 10,000 - 0.30 × 25,000 = 7,000 - 7,500 = -₹500` per trade (`-0.02R`).
4. - `1R = 50,00,000 × 0.0075 = ₹37,500`.
   - `Risk/share = 915 - 840 = ₹75`; `Reward/share = 840 - 615 = ₹225`; `Planned R/R = 225 / 75 = 3.00:1`.
   - `Shares = floor(37,500 / 75) = 500` shares.
   - `Notional = 500 × 840 = ₹4,20,000` (`8.40%` of equity).
5. Loss per share = `1,040 - 840 = ₹200`. Total realized loss = `500 × 200 = -₹1,00,000`, which is `-2.67R` (`-2.00%` of equity). Because the notional was capped at a modest `8.40%` of equity, even a severe overnight gap caused only a survivable `-2.00%` drawdown instead of an account blowup.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. What is the primary structural conflict between retail brokers and retail traders? | Brokers need high stock prices | Brokers earn revenue from trade volume/turnover regardless of client P&L | Brokers ban stop-losses | Brokers hold overnight macro positions | B |
| 2. Under random-walk noise, how does Signal-to-Noise Ratio scale with holding horizon `T`? | Linearly with `T` | Inversely with `T` | With `sqrt(T)` | It is constant across horizons | C |
| 3. What is the break-even hit rate for a strategy with a `3:1` slugging ratio (before costs)? | 50.0% | 33.3% | 25.0% | 20.0% | C |
| 4. A trader wins 80% of trades (`+₹10k`) and loses 20% (`-₹50k`). What is their per-trade expectancy? | `+₹6,000` | `₹0` | `-₹2,000` | `-₹10,000` | C |
| 5. In risk-first framing, which number is defined *first*? | Upside price target | Share count | Invalidation point & `1R` capital risk | Brokerage rebate | C |
| 6. Why can a tightly forced stop (`0.25 × ATR`) destroy expectancy even if it looks like `5:1` R/R? | It increases margin | Normal daily noise stops you out prematurely, collapsing hit rate `p` | It violates SEBI rules | It reduces brokerage | B |
| 7. Why do institutional desks favor 1-to-3 month horizons over 5-minute scalping? | Lower friction drag, higher fundamental SNR, and less HFT order-flow competition | Guaranteed 100% hit rate | Zero overnight gap risk | No research required | A |

---

## Glossary

- **Expectancy (`E`)**: The probability-weighted average profit or loss per trade (`p × AvgWin - (1 - p) × AvgLoss`); must be positive *net of all friction* to compound wealth.
- **Friction Drag**: The cumulative percentage of equity lost annually to brokerage, statutory taxes (STT, stamp duty, GST), bid-ask spread, and market-impact slippage.
- **Hit Rate (`p`)**: The fraction of closed trades that end profitably; meaningless in isolation without the slugging ratio.
- **Invalidation Point**: The price level or fundamental development that proves a trade thesis wrong and triggers disciplined exit.
- **Outcome Bias**: Judging the quality of a decision by its single-trade result rather than by the statistical soundness of the process.
- **`R`-Multiple**: A trade's profit or loss expressed as a multiple of initial planned risk (`1R`); standardizes evaluation across different stocks and account sizes.
- **Risk-First Framing**: Sizing every trade from maximum acceptable loss (`1R`) and thesis invalidation before evaluating profit targets.
- **Signal-to-Noise Ratio (SNR)**: Ratio of expected fundamental drift (`mu × T`) to random price volatility (`sigma × sqrt(T)`), improving with `sqrt(T)` over catalyst horizons.
- **Slugging Ratio (`S`)**: Ratio of average winning trade size to average losing trade size (`AvgWin / AvgLoss`), measuring payoff asymmetry.
- **Structural Edge**: A repeatable advantage grounded in market incentives, horizon mismatch, or institutional constraints rather than chart-pattern luck.

---

**Next:** [6.2 — Top-Down Macro-to-Micro Idea Generation, Catalysts & Variant Perception](02-macro-to-micro-idea-generation.md)
