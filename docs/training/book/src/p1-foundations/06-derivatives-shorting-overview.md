# 1.6 — Derivatives & Short-Selling Vehicles (Futures, Options, Swaps & SLBM)

> **Part I — Foundations of Capital Markets & Instruments** | **Focus:** First-Principles Derivatives Taxonomy, Futures & Options Payoffs, Swaps, Global vs. Indian Short-Selling Mechanics & Leverage Asymmetry | **PLO:** PLO-1 (Market Foundations), PLO-5 (Execution & Risk Controls) | **Prerequisites:** [1.2 — Exchanges & Settlement](02-markets-microstructure.md), [1.3 — Equities](03-equities-corporate-actions.md).

## Learning Objectives

- Classify derivatives by economic purpose (hedging, speculation, arbitrage) and contrast OTC Forwards with exchange-cleared Futures (daily MTM & margin).
- Compute exact expiration payoffs, breakevens, and risk asymmetry for Call and Put options (buyer's capped loss vs. writer's margin-backed obligation).
- Explain Interest-Rate Swaps and Currency Swaps in plain English as cash-flow exchanges without principal movement (for IRS).
- Master short-selling mechanics globally (prime-brokerage locate/borrow/rebate) versus India's exact regulatory reality (intraday MIS cash shorts, overnight Futures/Options shorts, and NSE SLBM).
- Quantify how derivative leverage amplifies small adverse moves into catastrophic margin calls and why short positions face asymmetric upside loss risk.

---

## 1. Taxonomy of Derivatives: Forwards vs. Futures

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A **derivative** is simply a side contract whose value is *derived* from an underlying asset (NIFTY 50, RELIANCE, USD/INR, gold, or interest rates). Imagine a wheat farmer worried prices will crash before harvest, and a bread baker worried prices will skyrocket. They sign a contract locking in `₹2,500/quintal` for delivery in 3 months.
- **Hedging:** Farmer and baker eliminate price uncertainty—transferring risk rather than gambling.
- **Speculation:** A trader who owns no farm and no bakery steps in to take the price risk in hopes of profit—providing essential liquidity!
- **Arbitrage:** A quant spots futures priced too high relative to spot + borrowing cost, sells futures and buys spot simultaneously, locking in risk-free spread and keeping markets aligned.

Now compare **Forwards** vs. **Futures**:
- A **Forward** is a private handshake (OTC — Over-the-Counter) between farmer and baker. Customizable, zero cash changes hands until Day 90—which means if wheat crashes to `₹1,500`, the baker might vanish and **default** (**counterparty risk**)!
- A **Future** moves that contract onto a regulated exchange (NSE F&O, MCX, CME) with standardized lot sizes and expiry dates. Remember the **Clearing Corporation (NSCCL)** from Chapter 1.2? It eliminates counterparty default via **daily Mark-to-Market (MTM)**: every single evening at market close, losers pay today's loss in cash into the clearinghouse and winners receive today's gain—so unpaid losses can never snowball for 90 days!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Fair Futures Price (Cost of Carry):  F_fair = S * (1 + r * T) - PV(Dividends)
Long Futures Daily MTM PnL:          MTM_t  = (F_t - F_{t-1}) * Lot_Size * Contracts
Short Futures Daily MTM PnL:         MTM_t  = (F_{t-1} - F_t) * Lot_Size * Contracts
```

```python
from decimal import Decimal, ROUND_HALF_UP

# Fair NIFTY Futures price (30 days to expiry, 7% risk-free rate, zero dividends)
spot = Decimal("24000")
r = Decimal("0.07")
t_years = Decimal("30") / Decimal("365")
fair_fut = spot * (Decimal("1") + r * t_years)

# Daily MTM ledger for 1 Long NIFTY Future (Lot = 25) entered at 24,140
lot = Decimal("25")
settlements = [Decimal("24140"), Decimal("24220"), Decimal("23980"), Decimal("24060")]
cum_pnl = Decimal("0")

print(f"Spot: ₹{spot} -> Theoretical 30-Day Fair Future: ₹{fair_fut.quantize(Decimal('0.01'), ROUND_HALF_UP)}")
for day in range(1, len(settlements)):
    daily_mtm = (settlements[day] - settlements[day - 1]) * lot
    cum_pnl += daily_mtm
    print(f"  Day {day}: {settlements[day-1]} -> {settlements[day]} | Daily MTM: ₹{daily_mtm:+8,.2f} | Cum PnL: ₹{cum_pnl:+8,.2f}")
```

Outputs:
- `Spot: ₹24000 -> Theoretical 30-Day Fair Future: ₹24138.08`
- `Day 1: 24140 -> 24220 | Daily MTM: ₹+2,000.00 | Cum PnL: ₹+2,000.00`
- `Day 2: 24220 -> 23980 | Daily MTM: ₹-6,000.00 | Cum PnL: ₹-4,000.00`
- `Day 3: 23980 -> 24060 | Daily MTM: ₹+2,000.00 | Cum PnL: ₹-2,000.00`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Futures trading at a premium to Spot means the market expects prices to rally!"** False! Even if everyone expects a flat market, Futures trade above Spot purely because of the **risk-free cost of carry** (`r * T`)—holding a future lets you earn `7%` T-Bill interest on the cash you didn't spend buying Spot. (Futures trade *below* Spot—backwardation—when a big dividend is due before expiry or heavy shorting pressure exists.)
- **Trap: Physical Delivery on Stock Futures.** In India, NIFTY/BANKNIFTY index derivatives are **cash-settled**, but all single-stock Futures & Options are **physically settled** at expiry! Forgetting to square off an open stock future into expiry week triggers steep physical-delivery margins (`40–100%`) and actual demat share delivery obligations.

---

## 2. Options & Swaps: Asymmetric Insurance & Cash-Flow Exchanges

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A Future forces *both* sides to perform—like a mandatory marriage. An **Option** is **one-sided insurance**:
- **Call Option:** The **right (not obligation)** to **BUY** an asset at a fixed Strike Price (`K`) on or before expiry. You pay a non-refundable upfront **Premium** (just like car insurance). If the stock rockets past `K`, you profit handsomely; if it crashes, you simply walk away—your loss is strictly capped at the premium paid!
- **Put Option:** The **right (not obligation)** to **SELL** an asset at Strike Price (`K`)—like buying crash insurance on your stock portfolio.
- **The Seller (Writer):** Acts as the insurance company! They pocket the upfront premium (capped max profit), but accept a **legally binding obligation** to pay out if disaster strikes—meaning huge/unlimited downside risk, which is why exchanges lock hefty upfront margin from option writers!

What about **Swaps**? Imagine two companies: Company A has a floating-rate bank loan (`Repo + 2%`) and hates interest-rate surprises; Company B has a fixed-rate `8%` loan and believes interest rates will fall. Through a bank, they sign an **Interest-Rate Swap (IRS)**: they never swap the underlying `₹100 Cr` loan principal—they simply trade the *difference* between fixed and floating interest every 6 months! A **Currency Swap** works the same way across two currencies (say, swapping USD debt payments for INR debt payments, usually exchanging principal at start and maturity).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Long Call Payoff at Expiry:   max(S_T - K, 0) - Premium      (Breakeven = K + Premium)
Short Call Payoff at Expiry:  Premium - max(S_T - K, 0)      (Max Profit = Premium; Loss Uncapped)
Long Put Payoff at Expiry:    max(K - S_T, 0) - Premium      (Breakeven = K - Premium)
Short Put Payoff at Expiry:   Premium - max(K - S_T, 0)      (Max Profit = Premium; Max Loss = K - Premium)
IRS Net Settlement (Payer):   Notional * (Floating_Rate - Fixed_Rate) * (Days / 365)
```

```python
from decimal import Decimal

# 1. NIFTY 24,000 Call Option (Premium ₹250, Lot = 25)
K, prem, lot = Decimal("24000"), Decimal("250"), Decimal("25")
print("--- NIFTY 24,000 Call (Long vs Short, 1 Lot = 25) ---")
for s_t in [Decimal("23500"), Decimal("24000"), Decimal("24250"), Decimal("24500"), Decimal("25000")]:
    intrinsic = max(s_t - K, Decimal("0"))
    long_pnl = (intrinsic - prem) * lot
    short_pnl = -long_pnl
    print(f"  Expiry {s_t}: Long PnL ₹{long_pnl:+9,.2f} | Short PnL ₹{short_pnl:+9,.2f}")

# 2. 6-Month Interest Rate Swap settlement on ₹100 Cr notional
notional = Decimal("1000000000")  # ₹100 Cr
fixed_rate = Decimal("0.0700")
floating_rate = Decimal("0.0760")
half_year = Decimal("0.5")
net_to_fixed_payer = notional * (floating_rate - fixed_rate) * half_year
print(f"\nIRS Net Cash Flow to Fixed-Rate Payer (6m): ₹{net_to_fixed_payer:,.2f}")
```

Outputs:
- `Expiry 23500: Long PnL ₹-6,250.00 | Short PnL ₹+6,250.00` (Buyer's loss stays capped at `-₹6,250`!)
- `Expiry 24250: Long PnL ₹    +0.00 | Short PnL ₹    -0.00` (Exact Breakeven!)
- `Expiry 25000: Long PnL ₹+18,750.00 | Short PnL ₹-18,750.00`
- `IRS Net Cash Flow to Fixed-Rate Payer (6m): ₹3,000,000.00` (`₹30 lakh`)

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Buying cheap out-of-the-money options is low risk because I can only lose ₹5,000."** False! Losing `100%` of your capital repeatedly on high-probability decaying lottery tickets destroys retail accounts faster than almost anything else (SEBI's own study found ~90% of individual F&O traders lose money). Low *rupee* outlay is not low *probability-of-ruin*!
- **Myth: "Selling options is easy 'passive monthly income' (80% win rate)."** Picking up pennies in front of a steamroller! One `4-sigma` gap move (like a surprise election result or COVID crash) can wipe out 24 months of collected option premiums in a single morning if unhedged.

---

## 3. Short-Selling Mechanics: Global Prime Brokerage vs. Indian Reality

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Normally you buy low first, then sell high later. **Short selling** flips the clock: you **sell high first**, wait for the price to drop, and **buy back ("cover") low later**. Why do healthy markets allow short selling?
1. **Hedging:** A long-term investor or market maker can short NIFTY futures to protect a stock portfolio during macro shocks without triggering capital-gains taxes on core holdings.
2. **Long-Short Portfolios:** Quants go long undervalued stocks and short overvalued peers to harvest pure relative alpha independent of market direction.
3. **Fraud & Bubble Detection:** Short sellers expose accounting fraud and prevent prices from detaching from reality.

How do you sell a share you do not own? **The plumbing differs dramatically between global markets (US/UK) and India:**

- **Global Prime-Brokerage Model (NYSE / NASDAQ / LSE):**
  1. **Locate & Borrow:** Your prime broker locates shares held by an institutional lender (e.g., a pension fund or Vanguard ETF) and lends them to you.
  2. **Sell:** You sell the borrowed shares into the market; the cash proceeds sit as collateral with the lender.
  3. **Rebate / Borrow Fee:** For easy-to-borrow stocks, you actually *earn* interest (**short rebate**) on the cash collateral; for crowded "hard-to-borrow" stocks, you pay a steep annualized **borrow fee** (sometimes `20–100%` p.a.!).
  4. **Recall & Short Squeeze Risk:** The lender can **recall** shares at any time, forcing you to buy back at terrible prices during a rally.

- **India's Regulatory Reality (NSE / BSE / SEBI):**
  Retail and institutional investors in India **cannot** simply hold an uncovered overnight short in the cash equity segment! Instead, India provides **three exact legal pathways**:
  1. **Intraday Cash Shorting (MIS):** Permitted on NSE/BSE cash equities, but positions **MUST** be squared off before market close (`~3:15–3:20 PM` IST)—otherwise you trigger a painful **short-delivery auction penalty**!
  2. **Overnight Shorting via Single-Stock & Index Futures / Options (F&O):** Selling a NIFTY or F&O-eligible stock Future (or buying Puts / writing Calls) is the dominant, liquid way to hold multi-day or multi-month short exposure in India. Requires upfront SPAN + Exposure margin and rolling contracts monthly.
  3. **NSE SLBM (Securities Lending & Borrowing Mechanism):** SEBI/NSE's exchange-cleared stock borrowing market (tenors up to 12 months, cleared by NSCCL with zero bilateral counterparty risk). A trader pays a transparent market-determined **lending fee** to borrow demat shares from institutional lenders, enabling true overnight short selling in the cash market (liquidity is concentrated in active F&O and arbitrage names).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Short Trade Gross PnL:      (Sell_Price - Cover_Price) * Qty
SLBM / Borrow Fee Cost:     Sell_Price * Qty * Annual_Borrow_Rate * (Days / 365)
Net Short PnL:              Gross_PnL - Borrow_Cost - Dividends_Owed_To_Lender
```

Notice a subtle rule: if a company pays a dividend while you are short borrowed shares, **YOU must pay that dividend in cash to the lender!**

```python
from decimal import Decimal, ROUND_HALF_UP

# Overnight Short via NSE SLBM: Short 500 shares @ ₹1,200, cover 30 days later @ ₹1,080
qty = Decimal("500")
sell_px = Decimal("1200")
cover_px = Decimal("1080")
borrow_rate = Decimal("0.08")   # 8% annualized SLBM borrow fee
days = Decimal("30")
dividend_during_short = Decimal("10")  # ₹10/share ex-date falls during borrow window!

gross_pnl = (sell_px - cover_px) * qty
borrow_cost = sell_px * qty * borrow_rate * (days / Decimal("365"))
div_payable = dividend_during_short * qty
net_pnl = gross_pnl - borrow_cost - div_payable

q2 = Decimal("0.01")
print(f"Short Gross Profit:   ₹{gross_pnl.quantize(q2, ROUND_HALF_UP):,}")
print(f"SLBM Borrow Fee (30d):₹{borrow_cost.quantize(q2, ROUND_HALF_UP):,}")
print(f"Dividend Owed Lender: ₹{div_payable.quantize(q2, ROUND_HALF_UP):,}")
print(f"Net Short Profit:     ₹{net_pnl.quantize(q2, ROUND_HALF_UP):,}")
```

Outputs:
- `Short Gross Profit:   ₹60,000.00`
- `SLBM Borrow Fee (30d):₹3,945.21`
- `Dividend Owed Lender: ₹5,000.00`
- `Net Short Profit:     ₹51,054.79`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Shorting has the exact same risk profile as going long."** Dead wrong! Buy a stock at `₹100` with cash: max loss is `-100%` (`₹0`), max gain is unlimited. Short a stock at `₹100`: max gain is capped at `+100%` (stock goes to `₹0`), while max loss is **theoretically unlimited** (if a short squeeze drives the stock to `₹400`, you lose **`-300%`**—three times the trade value!).
- **Trap: Shorting Non-F&O Small-Caps Overnight in India.** If a stock is neither in the F&O list nor actively offered on NSE SLBM, you legally **cannot** carry an overnight short position in India—designing a long-short small-cap strategy without verifying borrowability is a classic backtest fantasy.

---

## 4. Leverage & Margin Call Asymmetry

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Buying `₹6,00,000` of NIFTY shares in cash requires `₹6,00,000`. Controlling `₹6,00,000` of NIFTY Futures requires only about `₹75,000` in upfront margin—**`8x` leverage**!

Leverage acts like a megaphone wired to your equity curve: it multiplies gains by `8x`, AND multiplies losses by `8x`. Worse, it breaks recovery symmetry! If a `₹75,000` margin account takes a mere `-5%` move against its `₹6,00,000` NIFTY Future, you lose `₹30,000`—**`40%` of your entire capital gone overnight**. If NIFTY moves `-12.5%` against you, **`100%` of your margin is vaporized**, triggering an automatic **margin call / forced broker liquidation** at the exact bottom—so you never get to survive for the rebound!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Notional Exposure    = Futures_Price * Lot_Size * Contracts
Leverage Multiple    = Notional_Exposure / Margin_Posted
Margin Return (%)    = Asset_Return (%) * Leverage_Multiple
Wipeout Move (%)     = 1 / Leverage_Multiple
```

```python
from decimal import Decimal

fut_price = Decimal("24000")
lot = Decimal("25")
notional = fut_price * lot                  # ₹6,00,000
margin = Decimal("75000")                   # 12.5% initial margin -> 8x leverage
leverage = notional / margin

for move_pct in [Decimal("-0.02"), Decimal("-0.05"), Decimal("-0.125")]:
    pnl = notional * move_pct
    rem_margin = margin + pnl
    roe_pct = (pnl / margin) * Decimal("100")
    status = "MARGIN WIPEOUT / LIQUIDATED" if rem_margin <= Decimal("0") else "Margin Call Alert" if rem_margin < margin * Decimal("0.7") else "Healthy"
    print(f"Underlying {move_pct * Decimal('100'):+6.1f}% -> PnL ₹{pnl:+9,.2f} | Margin ROE {roe_pct:+6.1f}% | Equity ₹{rem_margin:8,.2f} ({status})")
```

Outputs:
- `Underlying   -2.0% -> PnL ₹-12,000.00 | Margin ROE  -16.0% | Equity ₹63,000.00 (Healthy)`
- `Underlying   -5.0% -> PnL ₹-30,000.00 | Margin ROE  -40.0% | Equity ₹45,000.00 (Margin Call Alert)`
- `Underlying  -12.5% -> PnL ₹-75,000.00 | Margin ROE -100.0% | Equity ₹    0.00 (MARGIN WIPEOUT / LIQUIDATED)`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "I only risked ₹75,000 because that's all I put in my broker account."** False! In a gap crash (e.g., `-18%` overnight gap), your Futures loss is `-₹1,08,000`—leaving a **negative `-₹33,000` debit balance** that you legally owe your broker!
- **Survival Rule of Institutional Desks:** Never confuse *exchange minimum margin* (`12.5%`) with *prudent risk capital*. Professional desks size positions by **notional exposure and volatility**, keeping `3x–5x` excess cash buffer behind every derivative contract so normal market noise never forces liquidation.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close this chapter and teach these four mechanisms out loud without peeking:

1. Explain why **daily Mark-to-Market (MTM)** and clearinghouse novation make exchange Futures dramatically safer against counterparty default than private OTC Forwards.
2. Sketch the expiry payoff shapes of a **Long Call**, **Short Call**, **Long Put**, and **Short Put**—and explain why buyers have capped losses while writers face margin calls.
3. Compare how a quant shorts a stock overnight on **NASDAQ** (prime-brokerage locate/borrow/rebate) versus on **NSE India** (intraday MIS vs. F&O Futures/Options vs. NSE SLBM).
4. Explain mathematically why `8x` leverage turns a routine `-5%` index pullback into a `-40%` capital drawdown.

```text
                [ Need Short Exposure in India? ]
                               |
          +--------------------+--------------------+
          |                                         |
    (Intraday Only)                            (Overnight / Multi-Day)
          |                                         |
          v                            +------------+------------+
  [ Cash MIS Short ]                   |                         |
  (Square-off by 3:15 PM)              v                         v
                             [ NSE F&O Market ]           [ NSE SLBM ]
                             (Short Stock/Index          (Borrow Demat Shares
                              Futures / Buy Puts)         for Cash Shorting)
```

---

## Tantra Verification Lab

### Lab Goal
Simulate an `8x`-leveraged NIFTY Futures MTM lifecycle alongside an unlevered cash position inside Tantra's `PaperSession`, and verify Call/Put option payoff symmetry and SLBM short-borrow net P&L in exact `Decimal`. Reference script: `tantra-examples/examples/options/01_option_chain.py`.

### Verified Python Code

```python
from decimal import Decimal
from tantra.paper import PaperSession
from tantra.instrument import InstrumentId

# 1. Compare Unlevered Spot Equity vs 8x Leveraged Futures MTM over a -5% drop
# Cash session: ₹6,00,000 cash buys 25 units @ ₹24,000 (1x exposure)
session = PaperSession(cash=Decimal("600000"), seed=16)
nifty = InstrumentId("NIFTYFUT", "NSE")

session.set_market_price(nifty, Decimal("24000"))
session.advance_to("2023-11-14T09:15:00Z")
session.place_order(nifty, "BUY", Decimal("25"), order_type="LIMIT", limit_price=Decimal("24000"))
session.advance_to("2023-11-14T09:16:00Z")
eq_start = session.equity()

# Price drops -5% to ₹22,800
session.set_market_price(nifty, Decimal("22800"))
session.advance_to("2023-11-14T15:15:00Z")
eq_end = session.equity()
mtm_pnl = eq_end - eq_start

# Same ₹30,000 MTM loss evaluated against 1x cash (₹6,00,000) vs 8x futures margin (₹75,000)
margin_posted = Decimal("75000")
unlevered_ret = (mtm_pnl / eq_start) * Decimal("100")
levered_ret = (mtm_pnl / margin_posted) * Decimal("100")

# 2. Protective Put Hedge check: Long 1 NIFTY 24,000 Put bought for ₹250 (Lot = 25)
put_cost = Decimal("250") * Decimal("25")
put_payoff = max(Decimal("24000") - Decimal("22800"), Decimal("0")) * Decimal("25")
hedged_pnl = mtm_pnl + put_payoff - put_cost

print(f"PaperSession MTM PnL (-5% move): ₹{mtm_pnl:,.2f}")
print(f"Unlevered (1x) Capital Impact:   {unlevered_ret:.2f}%")
print(f"Leveraged (8x) Margin Impact:    {levered_ret:.2f}%")
print(f"With 24,000 Protective Put:      Net PnL ₹{hedged_pnl:,.2f} (Loss capped at Put Premium ₹{put_cost:,.2f}!)")
```

### Expected Output
- `PaperSession MTM PnL (-5% move): ₹-30,000.00`
- `Unlevered (1x) Capital Impact:   -5.00%`
- `Leveraged (8x) Margin Impact:    -40.00%`
- `With 24,000 Protective Put:      Net PnL ₹-6,250.00 (Loss capped at Put Premium ₹6,250.00!)`

### Perturbation Challenge
Predict before running:
1. If `NIFTYFUT` instead crashes `-15%` (`24000 -> 20400`), what is the unhedged leveraged margin equity (`margin_posted + mtm_pnl`)? Does it go negative?
2. Under that exact same `-15%` crash, what is `hedged_pnl` when holding the `24,000` Protective Put? Why didn't the hedged loss grow beyond `-₹6,250`?
Run the script and verify your predictions.

### Hand-in Checklist
- [ ] Zero floats anywhere; all calculations use exact `Decimal` strings.
- [ ] Confirmed `8x` margin ROE amplification matches `Asset_Return * Leverage`.
- [ ] Verified Protective Put caps downside exactly at the option premium across arbitrary crash depths.

---

## Practice Problems

1. **Fair Futures Pricing:** Spot NIFTY is `25,000`, risk-free rate is `7.30%` p.a., and expiry is `20` days away (ignore dividends). Compute the theoretical fair Futures price.
2. **Long Put Payoff:** You buy 1 lot (`50` units) of a `24,000` Put at a premium of `₹180`. Compute your exact breakeven index level and total rupee P&L if expiry settles at (a) `24,300` and (b) `23,500`.
3. **Short Call Asymmetry:** A trader writes 1 lot (`50` units) of a `24,000` Call at `₹150`. What is their maximum possible rupee profit, and what is their rupee loss if a surprise rally sends expiry to `25,200`?
4. **Short-Selling Cost Audit:** A quant borrows 1,000 shares via NSE SLBM at `₹500` for `45` days at `6%` p.a. borrow fee and covers at `₹460`. No dividends occur. Compute gross and net rupee profit.
5. **Leverage & Margin Call:** You post `₹1,25,000` margin to control a `₹10,00,000` stock futures position. What is your leverage multiple, and what adverse percentage move in the stock wipes out `100%` of your posted margin?

### Solutions

1. `F = 25000 * (1 + 0.073 * 20 / 365) = 25000 * (1 + 0.004) = 25000 * 1.004 = ₹25,100.00`.
2. Breakeven = `24000 - 180 = 23,820`. (a) At `24,300`: Put expires worthless -> `-180 * 50 = -₹9,000.00`. (b) At `23,500`: Intrinsic `500`, net `+320 * 50 = +₹16,000.00`.
3. Max profit = `150 * 50 = +₹7,500.00`. At `25,200`: Intrinsic `1,200` -> Net PnL `(150 - 1200) * 50 = -1050 * 50 = -₹52,500.00` (7x the max profit!).
4. Gross profit = `(500 - 460) * 1000 = ₹40,000.00`. Borrow fee = `500000 * 0.06 * (45 / 365) = ₹3,698.63`. Net profit = **`₹36,301.37`**.
5. Leverage = `1000000 / 125000 = 8.0x`. Wipeout move = `1 / 8 = 12.50%` adverse move.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. Which feature eliminates bilateral counterparty default risk in exchange-traded Futures? | Higher brokerage | Clearinghouse novation & daily MTM | Longer maturities | Physical certificates | B |
| 2. The maximum loss of a **Call Option buyer** is: | Unlimited | Strike price | The upfront premium paid | Margin posted | C |
| 3. Which participant has a capped maximum profit equal to the premium collected? | Long Call holder | Long Put holder | Option writer (seller) | Long Futures holder | C |
| 4. In a plain-vanilla Interest-Rate Swap (IRS), what is exchanged on settlement dates? | Full notional principal | Only the net interest rate difference | Equity shares | Physical gold | B |
| 5. Can a retail trader in India legally carry an uncovered overnight short in the regular cash equity segment without borrowing? | Yes, indefinitely | Yes, up to 5 days | No—must square off intraday or use F&O / SLBM | Only on Fridays | C |
| 6. What happens if a stock goes ex-dividend while you hold a short position via stock borrow (SLBM or prime brokerage)? | You receive the dividend | You owe the dividend cash to the lender | Nothing happens | Your short auto-closes | B |
| 7. With `10x` leverage on a Futures contract, an adverse `-4%` price move reduces your margin equity by: | `-4%` | `-10%` | `-40%` | `-100%` | C |

---

## Glossary

- **Call Option:** Contract giving the buyer the right, not the obligation, to buy an underlying asset at a preset strike price on or before expiry.
- **Cost of Carry:** Financing cost (interest minus dividends/storage) explaining why futures normally trade at a spread to spot price.
- **Derivative:** Financial contract whose payoff derives from the price or rate of an underlying asset.
- **Interest-Rate Swap (IRS):** OTC agreement where two parties exchange fixed-rate and floating-rate interest cash flows on a shared notional principal.
- **Mark-to-Market (MTM):** Daily cash settlement of unrealized gains and losses on open futures positions through the clearing corporation.
- **Put Option:** Contract giving the buyer the right, not the obligation, to sell an underlying asset at a preset strike price (downside insurance).
- **Short Squeeze:** Rapid price surge forcing short sellers to buy back shares at escalating losses to meet margin calls or stock recalls.
- **SLBM (Securities Lending & Borrowing Mechanism):** NSE's exchange-cleared mechanism enabling market participants to borrow demat shares for overnight cash shorting or arbitrage.

**Next:** [2.1 — GDP, Output Gap, IIP, PMI & Rate-of-Change Dynamics](../p2-macro/01-gdp-growth-cycles.md)
