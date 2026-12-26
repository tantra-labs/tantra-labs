# 1.2 — How Capital Markets Work: Exchanges, Order Books & Settlement

> **Part I — Foundations of Capital Markets & Instruments** | **Focus:** Market Plumbing, Limit Order Books, Execution Friction & Post-Trade Settlement | **PLO:** PLO-1 (Market Foundations), PLO-5 (Execution & Risk Controls) | **Prerequisites:** [1.1 — Money, Compounding, Logs & Exact Decimal Math](01-math-compounding.md).

## Learning Objectives

- Distinguish primary markets (capital formation via IPO/DRHP) from secondary markets (liquidity and price discovery on NSE, BSE, MCX, NYSE, NASDAQ, LSE).
- Read a Limit Order Book (LOB) from first principles and calculate exact bid-ask spread, midpoint, depth, VWAP fill price, and market-impact slippage.
- Choose accurately between Market, Limit, Stop-Loss, and IOC order types and recognize each type's execution vs. price-certainty tradeoff.
- Map the roles and incentives of market participants: retail, DIIs, FII/FPIs, market makers, brokers, and merchant bankers.
- Trace the complete post-trade lifecycle across clearing corporations (NSCCL/ICCL), depositories (NSDL/CDSL), T+1 settlement, and upfront margin.

---

## 1. Primary vs. Secondary Markets & the Exchange Landscape

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Think of buying a car. When Maruti Suzuki builds a brand-new Swift and sells it to you at the showroom, the money goes straight to Maruti so they can build more factories. That is the **primary market**. Three years later, when you sell that same Swift to your neighbor on a used-car marketplace, Maruti receives zero rupees—the money moves from buyer to seller, and the marketplace just gives you confidence that you can sell whenever you need cash. That is the **secondary market**.

Without a vibrant secondary market, almost nobody would buy brand-new shares in an **IPO (Initial Public Offering)**, because their money would be trapped forever!

In India, an IPO follows a strict legal script overseen by SEBI:
1. The company hires **Merchant Bankers** (Book Running Lead Managers / BRLMs) to prepare a **DRHP (Draft Red Herring Prospectus)** disclosing risks, financials, and how the cash will be used.
2. After SEBI observations and roadshows, the company files the **RHP** with a price band (say, `₹480–₹500`) and opens a 3-day **book-building** window where institutional and retail investors bid.
3. Shares are allotted and listed on secondary exchanges: **NSE** (National Stock Exchange, dominant equity & equity-derivatives liquidity), **BSE** (Bombay Stock Exchange, Asia's oldest, home to SENSEX), and **MCX** (Multi Commodity Exchange for gold, crude, metals). Globally, the same secondary-market role is played by **NYSE** (hybrid floor/electronic), **NASDAQ** (all-electronic tech hub), and **LSE** (London Stock Exchange).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

In an IPO, **fresh issue** proceeds go to the company's balance sheet, while **Offer for Sale (OFS)** proceeds go to exiting early investors (promoters or VCs).

```text
Total IPO Size     = Fresh Issue + Offer for Sale (OFS)
Post-IPO Shares    = Pre-IPO Shares + Fresh Shares Issued
Post-Money Val     = Post-IPO Shares * Issue Price
Dilution %         = Fresh Shares Issued / Post-IPO Shares
```

```python
from decimal import Decimal

pre_ipo_shares = Decimal("80000000")     # 8 Cr shares
fresh_shares = Decimal("20000000")       # 2 Cr new shares (capital to company)
ofs_shares = Decimal("10000000")         # 1 Cr existing shares sold by early backers
issue_price = Decimal("500")             # ₹500 final cut-off price

fresh_proceeds = fresh_shares * issue_price
ofs_proceeds = ofs_shares * issue_price
total_ipo = fresh_proceeds + ofs_proceeds
post_ipo_shares = pre_ipo_shares + fresh_shares
post_money_mcap = post_ipo_shares * issue_price
dilution_pct = (fresh_shares / post_ipo_shares) * Decimal("100")

print(f"Total IPO Size:        ₹{total_ipo / Decimal('10000000'):.2f} Cr")
print(f"Cash to Company:       ₹{fresh_proceeds / Decimal('10000000'):.2f} Cr")
print(f"Cash to Selling SHs:   ₹{ofs_proceeds / Decimal('10000000'):.2f} Cr")
print(f"Post-Money Market Cap: ₹{post_money_mcap / Decimal('10000000'):.2f} Cr")
print(f"Fresh Issue Dilution:  {dilution_pct:.2f}%")
```

Outputs:
- `Total IPO Size:        ₹1500.00 Cr`
- `Cash to Company:       ₹1000.00 Cr`
- `Cash to Selling SHs:   ₹500.00 Cr`
- `Post-Money Market Cap: ₹5000.00 Cr`
- `Fresh Issue Dilution:  20.00%`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Every ₹1,500 Cr IPO pumps ₹1,500 Cr into growing the business."** False! Many IPOs are `80–100%` OFS—not a single rupee enters the company's bank account; you are purely providing an exit to venture capitalists or promoters. Always check the Fresh vs. OFS split in the DRHP.
- **Myth: "When I buy Infosys on NSE, Infosys gets my money."** False. Secondary trades swap cash and shares between two investors. The company benefits only indirectly (cheaper future equity raises and employee ESOP value).

---

## 2. The Limit Order Book (LOB), Spreads, Depth & Slippage

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a bustling vegetable mandi with two chalkboards:
- On the **left (Bids)**, buyers write the highest price they are willing to pay and how many kilos they want. The most generous buyer stands at the very top (**Best Bid**).
- On the **right (Asks / Offers)**, sellers write the lowest price they will accept and how many kilos they have. The cheapest seller stands at the very top (**Best Ask**).

The gap between the cheapest seller and the most generous buyer is the **bid-ask spread**—the instant toll you pay if you buy now and sell one second later.

Now suppose the cheapest seller only has 100 shares at `₹2,500.50`, and you impatiently shout *"Buy 350 shares right now at any price!"* You wipe out the first seller (`100` shares at `₹2,500.50`), climb up to the second seller (`150` shares at `₹2,501.00`), and bite into the third seller (`100` shares at `₹2,502.50`). Because your order was larger than the top level's **depth**, you pushed the price against yourself. That extra cost is **market impact / slippage**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Bid-Ask Spread (₹):   Spread     = Best_Ask - Best_Bid
Midpoint Price:       Mid        = (Best_Ask + Best_Bid) / 2
Relative Spread(bps): Spread_bps = (Spread / Mid) * 10000
Execution VWAP:       VWAP_fill  = Sum(qty_i * price_i) / Sum(qty_i)
Slippage vs Mid(bps): Slip_bps   = ((VWAP_fill - Mid) / Mid) * 10000   (for a BUY)
```

```python
from decimal import Decimal, ROUND_HALF_UP

# Snapshot of an NSE Limit Order Book (price, quantity)
asks = [
    (Decimal("2500.50"), Decimal("100")),
    (Decimal("2501.00"), Decimal("150")),
    (Decimal("2502.50"), Decimal("300")),
]
bids = [
    (Decimal("2500.00"), Decimal("200")),
    (Decimal("2499.50"), Decimal("250")),
    (Decimal("2498.00"), Decimal("400")),
]

best_bid = bids[0][0]
best_ask = asks[0][0]
spread = best_ask - best_bid
mid = (best_ask + best_bid) / Decimal("2")
spread_bps = (spread / mid) * Decimal("10000")

# Walk the Ask side with a Market BUY for 350 shares
order_qty = Decimal("350")
remaining = order_qty
total_cost = Decimal("0")

for price, avail_qty in asks:
    take = min(remaining, avail_qty)
    total_cost += take * price
    remaining -= take
    if remaining == Decimal("0"):
        break

assert remaining == Decimal("0"), "Insufficient book depth"
vwap_fill = total_cost / order_qty
slippage_vs_mid_inr = (vwap_fill - mid) * order_qty
slippage_vs_mid_bps = ((vwap_fill - mid) / mid) * Decimal("10000")

q2 = Decimal("0.01")
print(f"Best Bid / Ask:       ₹{best_bid} / ₹{best_ask} (Spread: ₹{spread}, {spread_bps.quantize(q2)} bps)")
print(f"Total Buy Cost:       ₹{total_cost.quantize(q2, ROUND_HALF_UP):,}")
print(f"VWAP Fill Price:      ₹{vwap_fill.quantize(q2, ROUND_HALF_UP)}")
print(f"Slippage vs Midpoint: ₹{slippage_vs_mid_inr.quantize(q2, ROUND_HALF_UP)} ({slippage_vs_mid_bps.quantize(q2)} bps)")
```

Outputs:
- `Best Bid / Ask:       ₹2500.00 / ₹2500.50 (Spread: ₹0.50, 2.00 bps)`
- `Total Buy Cost:       ₹875,450.00`
- `VWAP Fill Price:      ₹2501.29`
- `Slippage vs Midpoint: ₹362.50 (4.14 bps)`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Last Traded Price (LTP) is the price I can trade at."** False! In an illiquid small-cap or far-out-of-the-money option, LTP might be `₹40` from 20 minutes ago while Best Bid is `₹32` and Best Ask is `₹48`. Always inspect live Bid/Ask depth, never LTP alone.
- **Hidden Liquidity & Icebergs:** Institutional desks hide huge orders using **Iceberg orders** (displaying only `100` shares while `10,000` sit hidden behind them). Visible depth is a lower bound, not total liquidity—until panic hits, when resting quotes vanish in milliseconds.

---

## 3. Order Types & Market Participants

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Every order you send to an exchange forces a fundamental choice between **speed certainty** ("fill me NOW!") and **price certainty** ("never pay more than `₹X`"):
- **Market Order:** *"Fill me immediately at whatever prices sit on the book."* Guarantees execution (if depth exists), zero price protection.
- **Limit Order:** *"Buy at `₹2,500.00` or lower (or sell at `₹2,501.00` or higher)."* Guarantees price, zero guarantee of filling. Resting limit orders **add liquidity** ("makers"); marketable orders **consume liquidity** ("takers").
- **Stop-Loss Order (SL-Limit / SL-Market):** A sleeping order that wakes up only if the price crosses a **trigger price** (e.g., if stock drops to `₹2,450`, trigger a sell limit at `₹2,445`).
- **IOC (Immediate-or-Cancel):** Fill whatever quantity is immediately available at your limit price right now, and instantly cancel any unfilled remainder—never rest on the book.

Who sits on the other side of your trade?
- **Retail Investors:** Individuals trading modest tickets; high collective participation in India via SIPs and discount brokers.
- **DIIs (Domestic Institutional Investors):** Mutual funds, LIC, insurance firms, pension funds—steady local pools of capital.
- **FIIs / FPIs (Foreign Portfolio Investors):** Global pension funds, sovereign wealth funds, and hedge funds allocating across emerging markets; major drivers of large-cap flows and INR demand.
- **Market Makers:** Specialized firms continuously quoting both bids and asks. They earn tiny bid-ask spreads thousands of times a day, but lose money whenever an informed trader sweeps their stale quote (**adverse selection**).
- **Brokers & Merchant Bankers:** Brokers route orders, enforce upfront margin, and hold client accounts under SEBI rules; merchant bankers underwrite IPOs and M&A.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Why does a **Market Maker** widen spreads during volatile news? Because their expected profit per trade must cover adverse selection risk (`p_informed * move_size`).

```text
Market Maker Expected PnL per Share:
  E[PnL] = (1 - p_inf) * (Spread / 2) - p_inf * (Adverse_Move - Spread / 2)
Break-Even Half-Spread:
  Half_Spread* = p_inf * Adverse_Move
```

```python
from decimal import Decimal

# Calm market vs Earnings-day market maker quoting
for label, p_inf, move in [
    ("Calm Day", Decimal("0.05"), Decimal("4.00")),
    ("Earnings Shock", Decimal("0.35"), Decimal("20.00")),
]:
    half_spread = p_inf * move
    full_spread = half_spread * Decimal("2")
    print(f"{label:15s} -> Min Break-Even Spread: ₹{full_spread:.2f} (Half: ₹{half_spread:.2f})")
```

Outputs:
- `Calm Day        -> Min Break-Even Spread: ₹0.40 (Half: ₹0.20)`
- `Earnings Shock  -> Min Break-Even Spread: ₹14.00 (Half: ₹7.00)`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "A Stop-Loss guarantees I will exit at my trigger price."** Dangerous! If a stock closes at `₹1,000` and bad earnings cause it to gap open at `₹860` the next morning, an **SL-Market** order fills around `₹860` (huge slippage), while an **SL-Limit** with trigger `₹950` and limit `₹940` sits completely **unfilled** as the stock keeps falling!
- **Trap: Market Orders in Illiquid Options.** Placing a raw market order in an illiquid contract can trigger a "freak trade"—filling 20–50% away from fair value. Always use **marketable limit orders** (limit price capped a few ticks beyond Best Ask/Bid).

---

## 4. Clearing Corporations, Depositories, T+1 Settlement & Margin Lifecycle

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine you buy 100 shares of TCS from a stranger 1,500 km away. What stops the stranger from taking your ₹4,00,000 and never handing over the shares?

Enter the unsung hero of modern finance: the **Clearing Corporation** (**NSCCL / NSE Clearing Ltd** for NSE, **ICCL** for BSE). The instant your trade matches, the clearing corporation steps cleanly between buyer and seller through a legal process called **novation**: it becomes the **buyer to every seller** and the **seller to every buyer** (a Central Counterparty, or **CCP**). Even if the stranger goes bankrupt tonight, the clearing corporation guarantees your shares!

Where do electronic shares live? Not at your broker, and not on the exchange! They live in a **Depository**—**NSDL** (National Securities Depository Limited) or **CDSL** (Central Depository Services Limited)—accessed via your broker acting as a **Depository Participant (DP)**. Your shares sit in your personal **Demat account** legally segregated from the broker's own balance sheet.

Under **T+1 settlement** (adopted across Indian equities in January 2023, and by the US in May 2024; India is also piloting optional T+0), a trade executed on **Day T** settles cash pay-in and share pay-out by the next business day (**T+1**). To protect the clearinghouse between T and T+1, brokers collect **upfront margin** (`VaR + Extreme Loss Margin`) before your order even hits the exchange.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Cash Equity Upfront Margin = Trade Value * (VaR_Margin% + ELM%)
Settlement Pay-In (T+1)    = Trade Value + Statutory Charges - Upfront Margin Already Blocked
```

```python
from decimal import Decimal

qty = Decimal("200")
price = Decimal("2500.00")
trade_val = qty * price

# Typical large-cap equity upfront margin (~20% minimum under SEBI peak margin)
var_pct = Decimal("0.125")   # 12.5% VaR margin
elm_pct = Decimal("0.075")   # 7.5% Extreme Loss / additional margin -> 20% total
upfront_margin = trade_val * (var_pct + elm_pct)
t1_balance_payin = trade_val - upfront_margin

print(f"Trade Notional (Day T):      ₹{trade_val:,.2f}")
print(f"Upfront Margin Blocked (T):  ₹{upfront_margin:,.2f}")
print(f"Remaining Cash Pay-In (T+1): ₹{t1_balance_payin:,.2f}")
```

Outputs:
- `Trade Notional (Day T):      ₹500,000.00`
- `Upfront Margin Blocked (T):  ₹100,000.00`
- `Remaining Cash Pay-In (T+1): ₹400,000.00`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "If my broker goes bankrupt, my demat shares disappear."** False for settled shares held cleanly in your CDSL/NSDL demat account—those are legally yours and portable to another DP. What *is* at risk is idle uninvested cash or unauthorized pledged securities (which is why SEBI introduced OTP-based eDIS/pledge authentication and quarterly running-account settlement).
- **Edge Case: Short Delivery & Auction Market.** If a seller sells shares they forgot to deliver by T+1 pay-in, the clearing corporation buys the missing shares in a **T+2 auction market** and charges the defaulting seller any price penalty so the innocent buyer still receives shares (or close-out cash).

---

## Step 4: The Feynman Blank-Page Checkpoint

Put the book aside and teach these four mechanisms cleanly from memory:

1. Walk through the exact difference between **Fresh Issue** and **OFS** in an IPO, and explain why a secondary market must exist for primary capital raising to function.
2. Draw a 3-level Limit Order Book and demonstrate how a large Market Buy creates slippage even when the top-of-book spread is only 2 bps.
3. Explain why an **SL-Limit** order can fail to protect you during an overnight earnings gap-down.
4. Sketch the trade-to-settlement pipeline from Broker -> Exchange -> Clearing Corporation -> Depository under T+1.

```text
  [ Investor ]
       | (Order + Upfront Margin)
       v
  [ Broker / DP ] -----> [ Exchange (NSE/BSE) ]  (Matching Engine / LOB)
                                  |
                         (Matched Trade, Day T)
                                  v
                    [ Clearing Corp (NSCCL/ICCL) ]  (Novation / CCP Guarantee)
                          /               \
               (Cash Pay-In/Out)     (Share Pay-In/Out, T+1)
                        v                   v
                 [ Clearing Bank ]   [ Depository (NSDL/CDSL) ]
```

---

## Tantra Verification Lab

### Lab Goal
Simulate realistic limit-order submission, price matching, fills, cash updates, and event logging in Tantra's deterministic `PaperSession` engine. Observe how a resting Limit Buy below the market stays unfilled until the market price crosses it. Reference scripts: `tantra-examples/examples/03_order_lifecycle.py` and `tantra-examples/examples/basic/06_paper_trading.py`.

### Verified Python Code

```python
from decimal import Decimal
from tantra.paper import PaperSession
from tantra.instrument import InstrumentId

# 1. Start a deterministic paper session with ₹10,00,000 cash
session = PaperSession(cash=Decimal("1000000"), seed=7)
rel = InstrumentId("RELIANCE", "NSE")

# 2. Set initial market price to ₹2,500.00
session.set_market_price(rel, Decimal("2500"))
session.advance_to("2023-11-14T09:15:00Z")

# 3. Place a resting LIMIT BUY below market at ₹2,480 for 100 shares
session.place_order(
    rel,
    "BUY",
    Decimal("100"),
    order_type="LIMIT",
    limit_price=Decimal("2480"),
)
print(f"After resting limit @ 2480 -> Fills: {len(session.fills())}, Cash: ₹{session.cash()}")

# 4. Market drops to ₹2,480 -> resting limit fills!
session.set_market_price(rel, Decimal("2480"))
session.advance_to("2023-11-14T10:30:00Z")

print(f"After price hits 2480      -> Fills: {len(session.fills())}, Cash: ₹{session.cash()}")
print(f"Positions: {session.positions()}")
print(f"Equity:    ₹{session.equity()}")
print(f"Events:    {len(session.events())} lifecycle events recorded")
```

### Expected Output
- Before price drops to `2480`: `Fills: 0`, `Cash: ₹1000000`.
- After `set_market_price(rel, Decimal("2480"))` and advancing time: `Fills: 1`, `Cash` decreases by the fill notional (`₹2,48,000`, adjusted for any configured fees), `Positions` holds `100` shares of `RELIANCE`, and `Equity` reflects cash plus marked-to-market position value.

### Perturbation Challenge
Predict before running:
1. What happens if you place the Limit Buy at `limit_price=Decimal("2505")` while the market price is `2500`? Does it rest or fill immediately?
2. After filling at `2480`, if you call `session.set_market_price(rel, Decimal("2550"))` and advance time, what exact rupee change appears in `session.equity()` vs. `session.cash()`?
Modify the script and verify your predictions.

### Hand-in Checklist
- [ ] All cash, quantities, and prices use `Decimal("...")` strings.
- [ ] Confirmed resting limit order does not fill before price reaches `limit_price`.
- [ ] Verified `session.fills()`, `session.positions()`, `session.equity()`, `session.cash()`, and `session.events()`.

---

## Practice Problems

1. **IPO Capital Flow:** A company with 5 Cr pre-IPO shares issues 1 Cr fresh shares and promoters sell 1.5 Cr shares via OFS, all at `₹400`. How much cash enters the company, how much goes to promoters, and what is the post-money market cap?
2. **Order Book Walking:** The Ask side shows `₹100.00 x 50`, `₹100.50 x 100`, `₹102.00 x 200`. Best Bid is `₹99.80`. Compute the relative bid-ask spread in bps, and the exact VWAP fill price of a Market Buy for `200` shares.
3. **Slippage Calculation:** Using Problem 2, calculate the buyer's total rupee slippage and bps slippage relative to the pre-trade midpoint.
4. **Order Type Selection:** You hold 500 shares at `₹600` and want to exit automatically if price drops to `₹570`, but you refuse to sell below `₹565`. Which exact order type and parameters do you enter, and what risk remains?
5. **Post-Trade Plumbing:** On Monday (Day T), Priya buys 100 shares of HDFC Bank on NSE and Vikram sells 100 shares. Who is legally obligated to deliver shares to Priya on Tuesday (T+1), and which entity records her final ownership?

### Solutions

1. Cash to company (Fresh) = `1 Cr * 400 = ₹400 Cr`. Cash to promoters (OFS) = `1.5 Cr * 400 = ₹600 Cr`. Post-IPO shares = `5 + 1 = 6 Cr` -> Post-money market cap = `6 Cr * 400 = ₹2,400 Cr`.
2. Midpoint = `(99.80 + 100.00) / 2 = ₹99.90`. Spread = `₹0.20` -> `(0.20 / 99.90) * 10000 = 20.02 bps`. Market Buy for 200 shares: `50 * 100.00 + 100 * 100.50 + 50 * 102.00 = 5000 + 10050 + 5100 = ₹20,150.00`. VWAP = `20150 / 200 = ₹100.75`.
3. Slippage vs midpoint = `(100.75 - 99.90) * 200 = ₹170.00`. In bps: `(0.85 / 99.90) * 10000 = 85.09 bps`.
4. **Stop-Loss Limit (SL-L) SELL** with Trigger = `₹570.00`, Limit = `₹565.00`. Remaining risk: if the stock gaps directly from `₹572` to `₹550`, the order triggers but stays **unfilled**, leaving you exposed to further losses.
5. **NSCCL (NSE Clearing Ltd)** guarantees delivery via novation; **NSDL or CDSL** (whichever depository hosts Priya's demat account) records her legal ownership.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. In an IPO, proceeds from an Offer for Sale (OFS) go to: | The company's balance sheet | Existing selling shareholders | SEBI | The clearing corporation | B |
| 2. A resting Limit Buy order placed below Best Ask: | Removes liquidity | Adds liquidity | Guarantees instant fill | Eliminates adverse selection | B |
| 3. Which entity eliminates bilateral counterparty default risk through novation? | Merchant Banker | Depository (NSDL/CDSL) | Clearing Corporation (NSCCL/ICCL) | Stock Broker | C |
| 4. Where are your settled dematerialized equity shares legally stored? | On the broker's server | At NSDL or CDSL | Inside the NSE matching engine | At RBI | B |
| 5. An IOC (Immediate-or-Cancel) order that only partially fills will: | Rest the remainder on the book | Cancel the unfilled remainder immediately | Convert to a market order | Wait until T+1 | B |
| 6. Why do market makers widen spreads right before earnings announcements? | Higher brokerage fees | Higher adverse selection risk | Higher depository fees | Lower tick sizes | B |
| 7. Under T+1 equity settlement, a trade executed on Tuesday (no holidays) settles on: | Tuesday evening | Wednesday | Thursday | Friday | B |

---

## Glossary

- **Adverse Selection:** The risk a market maker faces when trading against a counterparty who possesses superior information about imminent price movement.
- **Bid-Ask Spread:** The difference between the lowest resting sell price (Best Ask) and highest resting buy price (Best Bid).
- **Clearing Corporation (CCP):** Central institution (NSCCL, ICCL) that guarantees trade settlement through novation and margin management.
- **Depository (NSDL / CDSL):** Electronic vault holding dematerialized securities in legally segregated investor accounts.
- **DRHP (Draft Red Herring Prospectus):** Preliminary legal filing submitted to SEBI disclosing an IPO candidate's financials, risks, and capital use.
- **Limit Order Book (LOB):** Real-time price-time priority ledger of all resting buy (bid) and sell (ask) limit orders on an exchange.
- **Novation:** Legal substitution where a clearing corporation replaces a single bilateral buyer-seller contract with two contracts—one with each party.
- **Slippage:** The difference between expected execution price (often pre-trade midpoint or arrival price) and actual volume-weighted fill price.

**Next:** [1.3 — Equities, Ownership, Share Math & Corporate Actions](03-equities-corporate-actions.md)
