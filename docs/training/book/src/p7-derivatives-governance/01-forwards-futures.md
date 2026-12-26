# 7.1 — Forwards & Futures: Cost of Carry, Basis, Margin, Rollover & FX

> **Part VII:** Derivatives, Hedging, Research Output & SEBI Governance
> **Focus:** Cost-of-carry pricing, cash-and-carry arbitrage, basis convergence, rollover yield, NSE SPAN + Exposure margin, daily MTM, and FX Covered Interest Rate Parity (CIRP)
> **PLO:** Derive fair futures prices for equities, indices, commodities, and currencies; compute daily MTM and margin calls; diagnose contango/backwardation roll drag and Open Interest buildup
> **Prerequisites:** Time value of money, compounding, equity dividends, and market microstructure from Parts I–V

## Learning Objectives

- Explain from first principles why a futures price is an **arbitrage tether**, not a crystal-ball forecast of future spot prices.
- Derive discrete and continuous **Cost of Carry** pricing formulas and construct cash-and-carry and reverse cash-and-carry arbitrage trades.
- Measure **basis**, distinguish **contango** from **backwardation**, and quantify monthly **rollover cost/yield** on NSE index and commodity futures.
- Compute **SPAN + Exposure initial margin**, effective leverage, daily **mark-to-market (MTM)** variation margin flows, and margin call thresholds.
- Price **USD/INR currency futures** using **Covered Interest Rate Parity (CIRP)** and structure exact importer/exporter hedges.
- Interpret **Open Interest (OI)** alongside price moves to distinguish genuine trend buildup from fragile short-covering or long unwinding.

---

## Concept 1: Cost of Carry & Cash-and-Carry Arbitrage

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine your neighbor owns a rare cricket bat worth ₹24,000 today. You want to buy it from him **one month from today**, locked at a fixed price right now. How should he price that one-month promise?

He does **not** need to guess whether cricket bats will become hotter or cooler next month! Instead, he looks at two cold, boring facts:
1. If he holds the bat for you for 30 days instead of selling it today and putting ₹24,000 in a bank FD, he **loses 30 days of interest**.
2. On the flip side, if the bat generates rental income (like a stock paying **dividends**) while sitting in his locker, he **keeps that income** during the 30 days.

So the fair 30-day forward price is simply: **Today's Spot Price + Interest Lost − Income Earned while holding it**. If anyone quotes a higher futures price on the exchange, a sharp trader borrows money at the bank, buys the bat today, sells the overpriced futures promise, sits on the bat for 30 days, delivers it, repays the loan, and pockets **free money**. That arbitrage loop acts like an iron leash tying the futures price to the spot price.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Let `S0` be today's spot price, `r` the annualized risk-free borrowing/lending rate, `q` the annualized continuous dividend (or convenience) yield, and `T` the time to expiry in years (`days / 365`).

```text
Discrete Cost of Carry:     F_simple = S0 × (1 + (r - q) × T)
Continuous Cost of Carry:   F_cont   = S0 × exp((r - q) × T)
Discrete Dividend Version:  F_div    = (S0 - PV(Dividends)) × exp(r × T)
```

Suppose NIFTY 50 Spot `S0 = ₹24,000`, risk-free rate `r = 7.0%`, index dividend yield `q = 1.2%`, and expiry is `30` days away (`T = 30 / 365`). If the 1-month NIFTY futures trades at `₹24,250` instead of fair value, an arbitrageur executes a **Cash-and-Carry Arbitrage**: borrow `₹24,000` per index unit (or `₹18,00,000` per 75-unit lot), buy the NIFTY basket, and short 1 NIFTY futures contract.

```python
from decimal import Decimal, ROUND_HALF_UP

S0 = Decimal("24000")
r = Decimal("0.07")
q = Decimal("0.012")
T = Decimal("30") / Decimal("365")
lot_size = Decimal("75")
F_mkt = Decimal("24250")

F_simple = S0 * (Decimal("1") + (r - q) * T)
F_cont = S0 * ((r - q) * T).exp()

arb_per_point = F_mkt - F_simple
arb_per_lot = arb_per_point * lot_size

print(f"Fair Futures (Simple):     ₹{F_simple.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
print(f"Fair Futures (Continuous): ₹{F_cont.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
print(f"Mispricing per point:      ₹{arb_per_point.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
print(f"Locked Arbitrage / Lot:    ₹{arb_per_lot.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
```

Exact output:
- `Fair Futures (Simple):     ₹24114.41`
- `Fair Futures (Continuous): ₹24114.68`
- `Mispricing per point:      ₹135.59`
- `Locked Arbitrage / Lot:    ₹10169.25` (before STT, brokerage, and basket impact cost)

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Short-Sale Bans & Stock Lending Friction (Reverse Cash-and-Carry Failure):** When futures trade *below* fair value (`F_mkt < F_fair`), arbitrage requires shorting the spot stock and buying futures. In India, Securities Lending and Borrowing (SLB) liquidity is thin for mid-caps; if you cannot borrow shares to short, futures can stay deeply discounted until expiry.
- **Unexpected Special Dividends:** If a company announces an unscheduled `₹40` special dividend going ex-date *before* expiry, `PV(Dividends)` jumps instantly and futures re-price below spot.
- **No-Arbitrage Band:** Brokerage, STT, stamp duty, bid-ask spread, and funding spreads between borrowing and lending create a deadband around `F_fair` where small mispricings are unexploitable.

---

## Concept 2: Basis, Contango, Backwardation & Rollover Yield

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine walking a dog on a retractable leash toward the park gate (Expiry Day). While you are still 30 minutes away from the gate, the dog can run slightly ahead of you (**Contango**: futures above spot) or lag behind sniffing a tree (**Backwardation**: futures below spot). The distance between the dog and you is the **Basis**.

As you step through the park gate at 3:30 PM on expiry day, the leash retracts to zero: the dog and you MUST be at the exact same spot (**Convergence**). Why? Because at expiry, a futures contract *is* the spot asset—any remaining gap would be instant, zero-wait free money.

Now suppose you want to stay invested in the dog-walk all year using monthly futures. Every expiry Thursday, you must close your expiring contract and buy the next month's contract (**Rollover**). If the market is in contango (next month costs more than today), you sell low and buy high every single month—a quiet leak called **negative roll yield**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Following standard NSE/derivatives desk convention:

```text
Basis                  = Futures_Price - Spot_Price
Contango               : Futures > Spot  (Basis > 0; typical for equities when r > q)
Backwardation          : Futures < Spot  (Basis < 0; heavy ex-dividend or tight commodity supply)
Roll Spread            = F_next - F_near
Monthly Roll Drag (%)  = (F_next - F_near) / F_near × 100
Annualized Roll Drag   = Monthly_Roll_Drag × 12
```

Notice the sign: for a **long** futures holder, rolling in contango (`F_next > F_near`) is a *cost* (paying the carry every month), whereas rolling in backwardation (`F_next < F_near`) generates a positive *roll yield*.

```python
from decimal import Decimal, ROUND_HALF_UP

# 1) Equity Index Rollover in Contango (NIFTY monthly roll)
F_near_expiry = Decimal("24500")
F_next = Decimal("24625")
roll_spread = F_next - F_near_expiry
monthly_roll_pct = (roll_spread / F_near_expiry) * Decimal("100")
annualized_roll_pct = monthly_roll_pct * Decimal("12")

# 2) Single-Stock Backwardation due to Ex-Dividend before Expiry
S_stock = Decimal("1000")
r = Decimal("0.07")
T = Decimal("30") / Decimal("365")
div_before_expiry = Decimal("40")
F_stock_fair = S_stock * (Decimal("1") + r * T) - div_before_expiry
basis_stock = F_stock_fair - S_stock

print(f"NIFTY Roll Spread:       +{roll_spread} pts ({monthly_roll_pct.quantize(Decimal('0.01'))}% / month)")
print(f"Annualized Roll Cost:    {annualized_roll_pct.quantize(Decimal('0.01'))}% p.a.")
print(f"Ex-Div Stock Futures:    ₹{F_stock_fair.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)} (Basis = ₹{basis_stock.quantize(Decimal('0.01'))})")
```

Exact output:
- `NIFTY Roll Spread: +125 pts (0.51% / month)`
- `Annualized Roll Cost: 6.12% p.a.`
- `Ex-Div Stock Futures: ₹965.75 (Basis = ₹-34.25)` — textbook dividend-driven backwardation.

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Commodity ETF Contango Decay:** Investors who buy long-only crude oil or natural gas futures ETFs often lose money even when spot oil rises 10%, because steep contango (storage + financing costs) bleeds 15%–25% per year in rollover costs.
- **Basis Blowup in Market Crashes:** During liquidity panics (e.g., March 2020), forced liquidation of leveraged longs pushes index futures to a deep discount (`Basis < -150` pts) temporarily—punishing hedgers who must unwind before expiry.
- **Physical Delivery Trap on NSE Single-Stock Futures:** Unlike cash-settled index futures, NSE single-stock futures are **physically settled**. Failing to close or roll before expiry forces full delivery of shares (or massive auction penalties), requiring 100% cash/stock instead of 15%–25% margin.

---

## Concept 3: Margin, Leverage & Daily MTM Mechanics

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

When you buy a house worth ₹18 lakh with a ₹2.16 lakh security deposit, you are not buying 12% of the house—you own **100% of the price swings**. If the house drops by ₹2.16 lakh (just 12%), your entire deposit is wiped out.

Exchanges refuse to wait 30 days to find out whether you can pay your losses. Instead, the Clearing Corporation (like NSE Clearing Limited, NCL) runs a **daily scoreboard** called **Mark-to-Market (MTM)**. Every single evening at closing settlement, losers pay cash into the clearinghouse and winners receive cash out. That way, default risk never piles up across weeks; at worst, a broker faces one day of adverse movement, covered by the **Initial Margin** (SPAN + Exposure).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

On NSE, total **Initial Margin** for a futures contract has two pillars:
1. **SPAN Margin** (Standard Portfolio Analysis of Risk): worst-case 1-day/2-day VaR scenario loss across price and volatility grids (acts as the **Maintenance Margin** floor).
2. **Exposure Margin**: an extra regulatory cushion (typically 2% for index futures, 3.5%+ for stocks) held above SPAN to protect against tail gaps.

```text
Notional Contract Value = Futures_Price × Lot_Size
Initial Margin          = SPAN_Margin + Exposure_Margin
Effective Leverage      = Notional_Value / Initial_Margin
Daily MTM P&L (Long)    = (F_today - F_prev) × Lot_Size × Num_Lots
Margin Call Trigger     : Account_Equity < Maintenance_Margin (SPAN)
Variation Margin Due    = Initial_Margin - Account_Equity  (top-up back to Initial)
```

Let's simulate a 1-lot long NIFTY futures position (`Lot_Size = 75`, `F0 = ₹24,000`, SPAN = `10%`, Exposure = `2%`) across two consecutive 300-point selloffs.

```python
from decimal import Decimal

lot_size = Decimal("75")
F0 = Decimal("24000")
notional = F0 * lot_size

span_margin = notional * Decimal("0.10")      # Maintenance floor
exposure_margin = notional * Decimal("0.02")
initial_margin = span_margin + exposure_margin
leverage = notional / initial_margin

equity = initial_margin
prev_price = F0
settlements = [Decimal("23700"), Decimal("23400")]

print(f"Notional: ₹{notional:,} | Initial Margin: ₹{initial_margin:,} | Leverage: {leverage:.2f}x")
for day, price in enumerate(settlements, start=1):
    mtm = (price - prev_price) * lot_size
    equity += mtm
    call = (initial_margin - equity) if equity < span_margin else Decimal("0")
    print(f"Day {day}: Settle=₹{price} | MTM=₹{mtm:,} | Equity=₹{equity:,} | Margin Call=₹{call:,}")
    if call > Decimal("0"):
        equity += call
    prev_price = price
```

Exact output:
- `Notional: ₹1,800,000 | Initial Margin: ₹216,000 | Leverage: 8.33x`
- `Day 1: Settle=₹23700 | MTM=₹-22,500 | Equity=₹193,500 | Margin Call=₹0`
- `Day 2: Settle=₹23400 | MTM=₹-22,500 | Equity=₹171,000 | Margin Call=₹45,000`

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Volatility-Driven Margin Spikes:** SPAN margin is NOT fixed! During a market crash, implied/realized volatility doubles, so the exchange raises SPAN margin overnight from 10% to 18%—triggering a margin call *even on flat days* and forcing leveraged funds to liquidate at the exact bottom.
- **Gap-Down Beyond Initial Margin:** Because futures are linear obligations (not capped like long options), an overnight 15% limit-down gap wipes out 100% of your margin *plus* leaves you owing debit cash to your broker.
- **Peak Margin Penalties (SEBI):** Under SEBI's intraday peak-margin rules, clearing corporations take random intraday snapshots; using intraday leverage beyond upfront SPAN + Exposure triggers statutory shortage penalties.

---

## Concept 4: Currency (FX) Futures, Covered Interest Rate Parity & Open Interest

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose a bank in Mumbai pays **6.75%** interest on Indian Rupees, while a bank in New York pays **4.50%** interest on US Dollars. Why doesn't everyone convert Dollars to Rupees, earn 6.75% in Mumbai, and convert back to Dollars risk-free?

Because the forward/futures exchange rate automatically offsets the interest rate gap! The currency with the **higher interest rate (INR)** MUST trade at a **forward discount** (more Rupees per Dollar in the future), so that the extra interest earned in India is exactly cancelled out when you convert back to USD. That airtight equilibrium is **Covered Interest Rate Parity (CIRP)**.

Meanwhile, to read who is aggressively positioning in any futures market (Index, Stock, Commodity, or FX), professionals track **Open Interest (OI)**—the total count of *live, unclosed contracts* (each contract has one buyer and one seller). Volume counts how many hands touched a cricket ball today; Open Interest counts how many players are still standing on the field with active bets.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For currency pair `DOMESTIC / FOREIGN` (e.g., `USD/INR` quoted as Rupees per 1 USD):

```text
Covered Interest Rate Parity (CIRP):
F_FX = S0 × (1 + r_INR × T) / (1 + r_USD × T)

NSE USD/INR Lot Size = USD 1,000
Exporter (receives USD later) -> SHORT USD/INR futures (locks in Rupee receipts)
Importer (pays USD later)     -> LONG  USD/INR futures (caps Rupee cost)
```

Let's price 3-month (`T = 0.25` year) USD/INR futures when `S0 = ₹84.00`, `r_INR = 6.75%`, `r_USD = 4.50%`, and hedge an Indian IT exporter expecting `USD 100,000`.

```python
from decimal import Decimal, ROUND_HALF_UP

S0 = Decimal("84.00")
r_inr = Decimal("0.0675")
r_usd = Decimal("0.0450")
T = Decimal("0.25")
fx_lot_usd = Decimal("1000")
export_receivable_usd = Decimal("100000")

F_fx = S0 * (Decimal("1") + r_inr * T) / (Decimal("1") + r_usd * T)
lots_to_short = export_receivable_usd / fx_lot_usd
locked_inr = export_receivable_usd * F_fx.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

print(f"Fair 3M USD/INR Futures: ₹{F_fx.quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)}")
print(f"Hedge Action:            SHORT {lots_to_short} lots of USD/INR futures")
print(f"Locked INR Revenue:      ₹{locked_inr:,.2f}")
```

Exact output:
- `Fair 3M USD/INR Futures: ₹84.4672`
- `Hedge Action: SHORT 100 lots of USD/INR futures`
- `Locked INR Revenue: ₹8,446,720.00`

#### Open Interest (OI) Four-Quadrant Interpretation Matrix

| Price Change | Open Interest Change | Market Signal | Institutional Interpretation |
| :--- | :--- | :--- | :--- |
| **Up** | **Up** | **Long Buildup** | Fresh aggressive buyers opening new contracts; trend confirmation |
| **Down** | **Up** | **Short Buildup** | Fresh aggressive sellers pressing shorts; bearish conviction |
| **Up** | **Down** | **Short Covering** | Trapped shorts buying back to exit; rally may fade once shorts finish |
| **Down** | **Down** | **Long Unwinding** | Longs booking profit or capitulating; washout often nears a floor |

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **RBI Regulatory Restriction on Retail FX Derivatives (2024):** RBI clarified that exchange-traded currency derivatives (ETCDs) in India involving INR require **underlying contracted/anticipated currency exposure** (except micro exemptions for permitted participants); speculative FX trading without underlying exposure violates FEMA rules.
- **Cross-Currency Basis & Sovereign Risk:** During dollar funding crunches, offshore NDF (Non-Deliverable Forward) USD/INR rates deviate sharply from domestic CIRP because dollars become scarce and capital controls impede pure arbitrage.
- **OI Ambiguity from Spreads & Arbitrage:** Rising OI does not always mean directional bets—a surge in cash-and-carry arbitrageurs shorting futures against spot baskets raises OI sharply without any bearish directional view.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and answer these four prompts aloud or on a blank sheet:

1. A friend insists: *"NIFTY futures is trading 120 points above spot, so big institutions must be super bullish for this month!"* Dismantle that fallacy in three sentences using Cost of Carry.
2. Derive from scratch why an Indian IT exporter receiving USD in 90 days must **short** USD/INR futures while an oil importer must **go long**, and show what happens to each hedger's combined P&L if INR strengthens from ₹84.47 to ₹82.00.
3. Explain why a futures contract's basis MUST converge to zero at expiry, and explain why a long-only commodity fund can lose money in a flat spot market.
4. Contrast a rally accompanied by rising OI against a rally accompanied by falling OI.

### ASCII Architecture: Cash-and-Carry Arbitrage & MTM Clearing Loop

```text
  [CASH-AND-CARRY ARBITRAGE LOOP]                [DAILY MTM CLEARING LOOP]
  When F_mkt > S0 × (1 + (r - q)T):
                                                 Long Trader        Short Trader
  1. Borrow S0 at rate r                              |                   |
          |                                      (Initial Margin = SPAN + Exposure)
          v                                           |                   |
  2. Buy Spot Asset (+S0)                             v                   v
     & Sell Futures (-F_mkt)                  +-----------------------------------+
          |                                   |  Clearing Corporation (NCL/ICCL)  |
          v                                   |  - Daily Settlement Mark (MTM)    |
  3. Hold to Expiry T:                        |  - Debits Loser / Credits Winner  |
     Collect yield q, deliver asset           |  - Margin Call if Equity < SPAN   |
          |                                   +-----------------------------------+
          v                                           |
  4. Repay S0(1+rT) -> Keep Risk-Free                 v
     Spread = F_mkt - F_fair                  Zero Credit Backlog Across Days
```

---

## Tantra Verification Lab

**Lab Goal:** Verify Cost-of-Carry fair value, compute multi-day futures MTM & margin calls, and validate spot-futures return correlation using Tantra's exact `Decimal` quant utilities. Also inspect the runnable microstructure script at `tantra-examples/examples/08_nifty_options_microstructure.py`.

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns
from tantra_examples import SampleInstruments, synthetic_bars


def fair_futures(spot: Decimal, r: Decimal, q: Decimal, days: int) -> Decimal:
    t = Decimal(days) / Decimal("365")
    return (spot * ((r - q) * t).exp()).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def simulate_mtm_ledger(
    prices: list[Decimal], lot_size: Decimal, span_pct: Decimal, exp_pct: Decimal
) -> tuple[Decimal, Decimal]:
    notional = prices[0] * lot_size
    span = notional * span_pct
    init_margin = notional * (span_pct + exp_pct)
    equity = init_margin
    total_calls = Decimal("0")
    for prev_p, curr_p in zip(prices, prices[1:]):
        equity += (curr_p - prev_p) * lot_size
        if equity < span:
            call = init_margin - equity
            total_calls += call
            equity += call
    return equity.quantize(Decimal("0.01")), total_calls.quantize(Decimal("0.01"))


# 1. Verify NIFTY Cost of Carry across 30 -> 0 DTE convergence
spot_series = [Decimal("24000"), Decimal("24150"), Decimal("23900"), Decimal("24300")]
dte_series = [30, 20, 10, 0]
r_rate = Decimal("0.07")
q_yield = Decimal("0.012")

futures_series = [fair_futures(s, r_rate, q_yield, d) for s, d in zip(spot_series, dte_series)]
for d, s, f in zip(dte_series, spot_series, futures_series):
    print(f"DTE={d:2d} | Spot=₹{s} | Futures=₹{f} | Basis=₹{(f - s):+.2f}")

# 2. Verify MTM & Margin Call engine
final_eq, calls = simulate_mtm_ledger(
    [Decimal("24000"), Decimal("23700"), Decimal("23400"), Decimal("23600")],
    lot_size=Decimal("75"),
    span_pct=Decimal("0.10"),
    exp_pct=Decimal("0.02"),
)
print(f"Final Margin Equity: ₹{final_eq} | Total Variation Calls: ₹{calls}")

# 3. Sample Tantra synthetic series & return verification
inst = SampleInstruments.nifty()
bars = synthetic_bars(inst, count=10)
closes = [Decimal(str(b.close)) for b in bars]
rets = returns(closes)
print(f"Loaded {len(bars)} synthetic bars for {inst.symbol}; computed {len(rets)} returns.")
```

**Expected Output:**
- Basis monotonically shrinks from `+₹114.68` at 30 DTE down to `+₹0.00` at 0 DTE (exact convergence).
- `Final Margin Equity: ₹231000.00 | Total Variation Calls: ₹45000.00` (after Day 2 top-up restores equity to `₹2,16,000` and Day 3 rebounds `+200 × 75 = +₹15,000`).
- Synthetic bars load cleanly and yield `9` period returns.

**Perturbation Challenge:**
1. Increase `q_yield` from `Decimal("0.012")` to `Decimal("0.095")` (high-dividend PSU stock). Verify that basis turns negative (backwardation) and still converges to `₹0.00` at `DTE = 0`.
2. Double `span_pct` overnight on Day 2 from `Decimal("0.10")` to `Decimal("0.20")` to simulate a volatility shock, and observe how much extra cash is demanded even before price moves further.

**Hand-in Checklist:**
- [ ] Zero floating-point literals anywhere in your script (`Decimal` only).
- [ ] Convergence table verified from 30 DTE to 0 DTE.
- [ ] Executed `python tantra-examples/examples/08_nifty_options_microstructure.py` and logged observed spot-futures basis behavior.

---

## Practice Problems

1. **Fair Index Futures:** Bank NIFTY spot is `₹51,000`, `r = 6.8%`, `q = 0.8%`, and time to expiry is `45` days. Compute the discrete simple-interest fair futures price.
2. **Arbitrage P&L:** In Problem 1, suppose Bank NIFTY futures trades at `₹51,500` (lot size `30`). Is it overpriced or underpriced? State the exact Cash-and-Carry trade and compute gross locked-in profit per lot.
3. **Daily MTM & Margin Call:** You short `2` lots of NIFTY futures (lot size `75`) at `₹24,200`. Initial margin is `12%` (SPAN `10%`, Exposure `2%`). Settlement prices on Days 1 and 2 are `₹24,450` and `₹24,750`. Compute your equity each day and any margin call required.
4. **Rollover Drag:** A systematic trend follower holds long gold futures (`₹75,000` per 10g). Every 2 months, the next-month contract trades `₹900` higher than the expiring contract. Compute the bimonthly and annualized simple roll cost percentage.
5. **CIRP & Importer Hedge:** Spot USD/INR is `₹85.00`, `r_INR = 6.50%`, `r_USD = 4.50%`, `T = 0.5` years (6 months). Compute the fair 6-month USD/INR futures price. How many NSE USD/INR lots (`USD 1,000` each) must an importer with a `USD 250,000` invoice buy?

### Solutions

1. `(r - q) × T = (0.068 - 0.008) × (45 / 365) = 0.06 × 45 / 365 = 2.7 / 365 = 0.00739726`. Fair price `F = 51,000 × 1.00739726 = ₹51,377.26`.
2. Overpriced by `51,500 - 51,377.26 = ₹122.74` per index point. Trade: Borrow `₹51,000 × 30 = ₹15,30,000`, buy Bank NIFTY spot basket, short 1 lot Bank NIFTY futures at `₹51,500`. Gross arbitrage profit = `122.74 × 30 = ₹3,682.20` per lot.
3. Notional = `2 × 75 × 24,200 = ₹36,30,000`. Initial margin = `12% = ₹4,35,600`; Maintenance (SPAN) = `10% = ₹3,63,000`.
   - Day 1 (Short loses when price rises +250 pts): MTM = `-250 × 150 = -₹37,500`. Equity = `4,35,600 - 37,500 = ₹3,98,100` (> `₹3,63,000`, no call).
   - Day 2 (Price rises +300 pts): MTM = `-300 × 150 = -₹45,000`. Equity = `3,98,100 - 45,000 = ₹3,53,100` (< `₹3,63,000` maintenance).
   - Margin call to restore to Initial Margin = `4,35,600 - 3,53,100 = ₹82,500`.
4. Bimonthly roll cost = `900 / 75,000 = 1.20%`. Over 6 rolls per year, annualized simple roll cost = `1.20% × 6 = 7.20% p.a.`.
5. `F_FX = 85.00 × (1 + 0.065 × 0.5) / (1 + 0.045 × 0.5) = 85.00 × 1.0325 / 1.0225 = ₹85.8313`. Importer buys `250,000 / 1,000 = 250` lots of USD/INR futures.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. Why does NIFTY futures normally trade above spot? | Bulls outnumber bears | Risk-free rate exceeds dividend yield | Exchange adds a 1% fee | Option sellers push it up | **B** |
| 2. What is the basis of a futures contract at exact expiry? | Equal to SPAN margin | Equal to interest rate `r` | Zero | Equal to dividend yield | **C** |
| 3. Which condition describes **backwardation**? | Futures > Spot | Futures < Spot | Volume > OI | SPAN > Exposure | **B** |
| 4. What happens if your equity falls below Maintenance (SPAN) margin? | Wait until expiry | Pay variation margin back to Initial Margin | Pay only ₹1 above SPAN | Leverage resets to 1x | **B** |
| 5. Under CIRP, if `r_INR > r_USD`, USD/INR futures trades at a: | Discount to spot | Equal to spot | Premium to spot | Negative price | **C** |
| 6. An Indian exporter expecting USD in 60 days hedges by: | Buying USD/INR futures | Selling USD/INR futures | Buying NIFTY futures | Doing nothing | **B** |
| 7. Price rises sharply while Open Interest drops sharply. This indicates: | Long Buildup | Short Buildup | Short Covering | Fresh institutional buying | **C** |

---

## Glossary

- **Basis:** The price difference between a futures contract and its underlying spot asset (`Futures − Spot`), which converges to zero at expiry.
- **Backwardation:** Market structure where futures trade below the spot price (`Basis < 0`), often due to large upcoming dividends or acute commodity scarcity.
- **Cash-and-Carry Arbitrage:** Risk-free trade exploiting overpriced futures by borrowing funds, buying the spot asset, and shorting futures until expiry.
- **Contango:** Market structure where futures trade above the spot price (`Basis > 0`), reflecting positive net financing/storage costs.
- **Covered Interest Rate Parity (CIRP):** No-arbitrage condition linking spot FX, forward/futures FX, and domestic vs. foreign interest rates.
- **Exposure Margin:** Additional regulatory margin buffer collected above SPAN margin on Indian exchanges to absorb extreme market gaps.
- **Mark-to-Market (MTM):** Daily settlement mechanism debiting losing accounts and crediting winning accounts in cash to eliminate counterparty default accumulation.
- **Open Interest (OI):** Total number of active, unclosed derivative contracts currently held across market participants.
- **Rollover Yield / Cost:** Return gained (in backwardation) or lost (in contango) when closing an expiring futures contract and opening the next expiry.
- **SPAN Margin:** Portfolio risk-based minimum margin calculated via worst-case price and volatility scenarios, serving as the maintenance floor.

---

**Next:** [7.2 — Options from First Principles: Payoffs, Put-Call Parity, Black-Scholes & Greeks](02-options-pricing-strategies.md)
