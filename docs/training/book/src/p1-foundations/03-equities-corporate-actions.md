# 1.3 — Equities, Ownership, Share Math & Corporate Actions

> **Part I — Foundations of Capital Markets & Instruments** | **Focus:** Residual Ownership, Free-Float Indexing, Corporate Action Price Math & Banking Metrics | **PLO:** PLO-1 (Market Foundations), PLO-2 (Fundamental & Equity Valuation) | **Prerequisites:** [1.2 — How Capital Markets Work](02-markets-microstructure.md).

## Learning Objectives

- Explain ordinary vs. preference equity as residual claims inside the corporate capital-stack waterfall.
- Distinguish face value, book value, market value, full market cap, and free-float market cap (the exact engine behind NIFTY 50 weights).
- Compute EPS, DPS, dividend yield, and exact theoretical ex-date price adjustments for dividends, stock splits, bonus issues, rights issues, and buybacks.
- Debunk the "free shares" illusion behind 1:1 bonus issues and splits using exact `Decimal` share math.
- Interpret core banking-sector metrics (NIM, GNPA/NNPA, CASA, CAR) needed to read India's heavyweight financial stocks.

---

## 1. Equity Ownership & the Capital-Stack Waterfall

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine you and three friends pool money to run a food truck. Bank A lends you money secured against the truck itself (**Secured Debt**). Friend B lends you money on a handshake (**Unsecured Debt**). Aunt C invests money with a promise: *"Pay me a fixed 8% dividend every year before you pay yourselves, though I don't need voting rights"* (**Preference Shares**). You put in the remaining money and own the business (**Ordinary / Common Equity**).

If the business shuts down and sells everything, cash pours down a **waterfall** of buckets: Bank A fills its bucket first, then Friend B, then Aunt C. Only whatever spills out at the very bottom belongs to you—the **residual claimant**. That sounds scary on the downside (your payout can hit `₹0`), but look at the upside: Bank A and Aunt C are capped at their fixed interest/dividend, while if the food truck turns into a nationwide restaurant chain, **100% of the unlimited upside belongs to ordinary equity**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Waterfall Recovery Priority:
  1. Secured Debt        -> paid first up to claim
  2. Unsecured Debt      -> paid from remainder
  3. Preference Equity   -> paid from remainder
  4. Ordinary Equity     -> receives max(0, Liquidation_Value - All_Senior_Claims)
```

```python
from decimal import Decimal

claims = [
    ("Secured Debt", Decimal("350")),
    ("Unsecured Debt", Decimal("150")),
    ("Preference Shares", Decimal("60")),
]

for scenario, assets in [("Healthy Exit (₹600 Cr)", Decimal("600")), ("Distressed Exit (₹450 Cr)", Decimal("450"))]:
    rem = assets
    print(f"--- {scenario} ---")
    for name, claim in claims:
        paid = min(rem, claim)
        rem -= paid
        rec_pct = (paid / claim) * Decimal("100")
        print(f"  {name:18s}: Paid ₹{paid:6.2f} Cr ({rec_pct:6.2f}% recovery)")
    print(f"  {'Ordinary Equity':18s}: Residual ₹{rem:6.2f} Cr")
```

Outputs:
- In the `₹600 Cr` exit: Secured `₹350 Cr`, Unsecured `₹150 Cr`, Preference `₹60 Cr`, Ordinary Equity `₹40 Cr`.
- In the `₹450 Cr` distressed exit: Secured gets `₹350 Cr (100%)`, Unsecured gets `₹100 Cr (66.67%)`, Preference & Ordinary Equity get `₹0.00 Cr`.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Equity holders own the company's cash pile."** Partially true—you own the cash *net of debt and senior claims*. A company with `₹500 Cr` cash and `₹1,200 Cr` debt is heavily indebted, not cash-rich.
- **Limited Liability:** Even if assets fall below debt (`₹450 Cr` vs. `₹500 Cr`), ordinary shareholders cannot be forced to pay the missing `₹50 Cr` out of their personal bank accounts. Your equity payoff is floored at `₹0` (making equity economically similar to a call option on the firm's assets!).

---

## 2. Face Value, Book Value, Market Cap, Free-Float & EPS/DPS

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A single share wears three completely different price tags—mixing them up is a classic beginner error:
1. **Face Value (Par Value):** An accounting birth-certificate stamp (often `₹1`, `₹2`, or `₹10` in India). Dividends declared as "500% dividend" mean `500%` of **Face Value** (`₹10` on a `₹2` face value), NOT `500%` of market price!
2. **Book Value per Share:** Accounting net worth (`Share Capital + Reserves`) divided by total shares—what the historical balance sheet says each share is worth.
3. **Market Value (CMP):** What buyers and sellers actually pay on the exchange right now, reflecting *future* profit expectations.

Multiply Market Price by Total Shares to get **Full Market Cap**. Now ask: if a founding family owns `75%` of a company and never sells, can global index funds actually buy all `100%`? No—only the `25%` **free float** trades publicly! That is why **NIFTY 50** and **SENSEX** weight stocks by **Free-Float Market Cap**, not Full Market Cap.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Book Value / Share  = (Share Capital + Reserves) / Total Shares
Full Market Cap     = Total Shares * Market Price
Free-Float MCap     = Full Market Cap * IWF   (Investable Weight Factor = public float %)
Index Weight_i      = Free-Float MCap_i / Sum_j(Free-Float MCap_j)
EPS                 = Net Profit Available to Common / Total Shares
DPS                 = Total Common Dividends / Total Shares
Dividend Yield      = DPS / Market Price
```

```python
from decimal import Decimal

# Balance sheet & valuation check
shares = Decimal("100000000")       # 10 Cr shares
face_value = Decimal("2")
reserves = Decimal("4800000000")    # ₹480 Cr
net_profit = Decimal("1200000000")  # ₹120 Cr
payout_ratio = Decimal("0.25")
cmp = Decimal("200")

share_capital = shares * face_value
book_equity = share_capital + reserves
bvps = book_equity / shares
eps = net_profit / shares
dps = eps * payout_ratio
div_yield = (dps / cmp) * Decimal("100")

print(f"Face Value: ₹{face_value} | BVPS: ₹{bvps} | CMP: ₹{cmp} (P/B = {cmp / bvps:.2f}x)")
print(f"EPS: ₹{eps:.2f} | DPS: ₹{dps:.2f} (150% of FV!) | Dividend Yield: {div_yield:.2f}%")

# Free-float index weighting: Stock A vs Stock B
ff_a = Decimal("50000") * Decimal("0.40")  # ₹50,000 Cr Full MCap, 40% free float
ff_b = Decimal("30000") * Decimal("1.00")  # ₹30,000 Cr Full MCap, 100% free float
total_ff = ff_a + ff_b
print(f"Index Weights -> Stock A: {(ff_a / total_ff) * Decimal('100'):.2f}%, Stock B: {(ff_b / total_ff) * Decimal('100'):.2f}%")
```

Outputs:
- `Face Value: ₹2 | BVPS: ₹50 | CMP: ₹200 (P/B = 4.00x)`
- `EPS: ₹12.00 | DPS: ₹3.00 (150% of FV!) | Dividend Yield: 1.50%`
- `Index Weights -> Stock A: 40.00%, Stock B: 60.00%` (Stock B dominates the index despite having a `40%` smaller total market cap!)

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Company X announced a 1,000% dividend, so I'll 10x my money!"** False! On a `₹1` face-value stock trading at `₹1,000`, a `1,000%` dividend is `₹10/share`—a modest `1.00%` dividend yield! Always convert declared dividends into **rupees per share** and **dividend yield**.
- **Myth: "Low share price means a cheap stock."** A stock at `₹50` with 100 Cr shares (`₹5,000 Cr` market cap) is far bigger than a stock at `₹2,000` with 1 Cr shares (`₹2,000 Cr` market cap). Never judge cheapness by per-share price; judge by **market cap vs. earnings/cash flow**.

---

## 3. Corporate Actions & Ex-Date Price Adjustment Math

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine you own a whole pizza worth `₹1,000`.
- **Stock Split (1:5):** You slice the pizza into 5 slices worth `₹200` each. Do you have more pizza? No! Face value splits (`₹10 -> ₹2`), share count multiplies by `5`, and share price divides by `5`.
- **Bonus Issue (1:1):** The pizzeria takes money from its "Retained Reserves" pocket, moves it into its "Share Capital" pocket, and hands you 1 extra share for every 1 share you own (keeping Face Value unchanged). Your `100` shares at `₹1,000` become `200` shares at `₹500`. Total value before: `₹1,00,000`. Total value after: `₹1,00,000`. **A bonus issue creates ZERO instant wealth!**
- **Dividend (Interim / Final):** The company hands you `₹20` cash out of its bank account. Since the company now holds `₹20` less cash per share, the stock theoretically opens `₹20` lower (`₹500 -> ₹480`) on the **ex-date**.
- **Rights Issue:** Existing shareholders get a coupon to buy new shares at a discount to market price (to prevent dilution).
- **Buyback:** The company uses excess cash to repurchase and extinguish its own shares (via Tender Offer or Open Market), giving remaining owners a bigger slice of future profits.
- **Demerger / Merger / Delisting:** Splitting one conglomerate into two focused listed entities (demerger), combining two firms via a swap ratio (merger), or buying out public shareholders to go private (delisting, often via reverse book building).

**Ex-Date vs. Record Date:** The **Record Date** is the day the company checks the NSDL/CDSL register to see who owns shares. Under India's **T+1 settlement**, if you buy on the Record Date itself, shares only arrive in your demat on `T+1` (too late!). Therefore, under T+1, the **Ex-Date equals the Record Date**: you must buy **at least one trading day before the Ex-Date** (cum-date) to receive the dividend, split, or bonus.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Ex-Dividend Price:   P_ex_div   = P_cum - DPS
Split (1:k):         P_ex_split = P_cum / k               (Qty_new = Qty_old * k)
Bonus (a:b):         P_ex_bonus = P_cum * b / (a + b)     (a new shares for every b held)
Rights TERP (a:b):   TERP       = (b * P_cum + a * P_sub) / (b + a)
Value of 1 Right:    Right_Val  = P_cum - TERP            (per existing share)
```

```python
from decimal import Decimal

# 1. Bonus Issue 1:1 (a=1 new for b=1 held)
qty_old, price_cum = Decimal("100"), Decimal("1000")
wealth_before = qty_old * price_cum
qty_after_bonus = qty_old * Decimal("2")
price_ex_bonus = price_cum * Decimal("1") / Decimal("2")
wealth_after = qty_after_bonus * price_ex_bonus
assert wealth_before == wealth_after, "Bonus creates zero instant wealth"

# 2. Rights Issue: 1 new share for every 4 held at ₹400 when CMP = ₹600
b, a = Decimal("4"), Decimal("1")
p_cum_r, p_sub = Decimal("600"), Decimal("400")
terp = (b * p_cum_r + a * p_sub) / (b + a)
right_val_per_old_share = p_cum_r - terp

# 3. Buyback EPS accretion: ₹100 Cr profit, 10 Cr shares -> buy back 1 Cr shares
eps_before = Decimal("100") / Decimal("10")
eps_after = Decimal("100") / Decimal("9")  # assuming zero foregone interest for purity

print(f"1:1 Bonus -> Before: {qty_old} x ₹{price_cum} = ₹{wealth_before:,} | After: {qty_after_bonus} x ₹{price_ex_bonus} = ₹{wealth_after:,}")
print(f"Rights 1:4 @ ₹400 (CMP ₹600) -> TERP: ₹{terp:.2f} | Value of Right: ₹{right_val_per_old_share:.2f}/share")
print(f"Buyback 10% shares -> EPS rises from ₹{eps_before:.2f} to ₹{eps_after:.2f}")
```

Outputs:
- `1:1 Bonus -> Before: 100 x ₹1000 = ₹100,000 | After: 200 x ₹500 = ₹100,000`
- `Rights 1:4 @ ₹400 (CMP ₹600) -> TERP: ₹560.00 | Value of Right: ₹40.00/share`
- `Buyback 10% shares -> EPS rises from ₹10.00 to ₹11.11`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Buy a stock the day before ex-date to pocket a free dividend!"** Pure fantasy! On ex-date morning, the exchange reference price adjusts down by the dividend (`₹500 -> ₹480`), AND in India dividends are taxed at your income slab rate—so dividend-capture chasing often loses money after tax and brokerage!
- **Backtest Killer: Unadjusted Historical Prices!** If you feed raw unadjusted prices across a `1:5` split into a momentum strategy, the algorithm sees an `-80%` single-day crash and panics. Quant databases must maintain **split- and bonus-adjusted prices** (and total-return series for dividends).
- **Ignoring Rights Entitlements (REs):** If you neither subscribe to a discounted rights issue nor sell your traded Rights Entitlement on NSE/BSE, you suffer pure wealth dilution from `₹600` down to `₹560` with nothing to offset it!

---

## 4. Banking-Sector Terminology (NIM, NPA, CASA, CAR)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Financials (HDFC Bank, ICICI Bank, SBI, Kotak, Axis) make up roughly a third of NIFTY 50, yet normal factory ratios fail on banks because **money itself is a bank's raw material**. Four dashboard dials tell you whether a bank is healthy or ticking like a time bomb:
1. **CASA Ratio (Current Account + Savings Account % of Total Deposits):** Current accounts pay `0%` interest and savings accounts pay ~`3%`, whereas Fixed Deposits cost `7%`. A high CASA ratio means cheap raw material!
2. **NIM (Net Interest Margin):** The spread between what the bank earns lending money out and what it pays depositors, divided by earning assets—a bank's core gross margin.
3. **GNPA / NNPA (Gross & Net Non-Performing Assets):** Loans where borrowers stopped paying interest/principal for `90+` days. **GNPA** is total bad loans before setting aside safety reserves (**Provisions**); **NNPA** is the remaining unprovided bad-loan wound.
4. **CAR / CRAR (Capital Adequacy Ratio):** The bank's shock-absorber equity cushion divided by its **Risk-Weighted Assets (RWA)** (government bonds carry `0%` risk weight; unsecured personal loans carry `125%`). RBI mandates a strict minimum cushion (`9%` + `2.5%` Capital Conservation Buffer = `11.5%`).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
CASA Ratio = (Current Deposits + Savings Deposits) / Total Deposits
NIM        = (Interest Earned - Interest Expended) / Average Earning Assets
GNPA %     = Gross NPAs / Gross Advances
PCR %      = Provisions / Gross NPAs
NNPA %     = (Gross NPAs - Provisions) / (Gross Advances - Provisions)
CAR %      = (Tier 1 Capital + Tier 2 Capital) / Risk-Weighted Assets (RWA)
```

```python
from decimal import Decimal

# Sample Indian private-sector bank (figures in ₹ Cr)
current_dep, savings_dep, total_dep = Decimal("1800"), Decimal("2700"), Decimal("10000")
int_earned, int_expended, avg_assets = Decimal("1100"), Decimal("650"), Decimal("10000")
gross_adv, gross_npa, provisions = Decimal("10000"), Decimal("400"), Decimal("300")
tier1_cap, tier2_cap, rwa = Decimal("1350"), Decimal("150"), Decimal("10000")

casa = ((current_dep + savings_dep) / total_dep) * Decimal("100")
nim = ((int_earned - int_expended) / avg_assets) * Decimal("100")
gnpa = (gross_npa / gross_adv) * Decimal("100")
pcr = (provisions / gross_npa) * Decimal("100")
nnpa = ((gross_npa - provisions) / (gross_adv - provisions)) * Decimal("100")
car = ((tier1_cap + tier2_cap) / rwa) * Decimal("100")

print(f"CASA: {casa:.2f}% | NIM: {nim:.2f}% | CAR: {car:.2f}%")
print(f"GNPA: {gnpa:.2f}% | PCR: {pcr:.2f}% | NNPA: {nnpa:.2f}%")
```

Outputs:
- `CASA: 45.00% | NIM: 4.50% | CAR: 15.00%`
- `GNPA: 4.00% | PCR: 75.00% | NNPA: 1.03%`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Highest NIM always means the best bank."** False! A bank lending recklessly to risky subprime borrowers posts a sky-high `8%` NIM during boom years—right before `10%` of loans default in a downturn and wipe out its entire Tier-1 capital. Always pair **NIM** with **credit cost / GNPA**.
- **Trap: Low NNPA hiding weak PCR or evergreening.** A bank can make NNPA look low by aggressively writing off loans or restructuring troubled borrowers ("evergreening"). Check **slippage ratio** (fresh NPAs added this year) and **PCR** (`>70%` is generally conservative).

---

## Step 4: The Feynman Blank-Page Checkpoint

Close the chapter and teach these four concepts cleanly from memory:

1. Draw the corporate **capital-stack waterfall** and explain why ordinary equity has capped downside (`₹0`) and uncapped upside.
2. Explain why a company with `₹50,000 Cr` full market cap can have a *smaller* weight in NIFTY 50 than a `₹30,000 Cr` company.
3. Prove on a napkin why a `1:1` bonus issue changes share count and price, transfers Reserves to Share Capital, and adds **₹0** to investor wealth.
4. Connect **CASA -> NIM -> GNPA/NNPA -> CAR** in one causal sentence explaining how a healthy bank survives a recession.

```text
  [ High CASA Deposits ] ---> [ Lower Cost of Funds ] ---> [ Healthy NIM ]
                                                                 |
  [ Low GNPA / High PCR ] --> [ Low Credit Losses ] -----> [ Retained Profit ]
                                                                 |
                                                                 v
                                                  [ Stronger Tier-1 CAR ]
```

---

## Tantra Verification Lab

### Lab Goal
Build a corporate-action adjustment verifier in exact `Decimal` alongside Tantra's `PaperSession` to verify that a `1:5` stock split and a `1:1` bonus preserve portfolio market equity exactly, while tracking how `PaperSession` marks positions to market. Reference script: `tantra-examples/examples/basic/06_paper_trading.py`.

### Verified Python Code

```python
from decimal import Decimal
from tantra.paper import PaperSession
from tantra.instrument import InstrumentId

# 1. Buy 100 shares of INFY at ₹1,500 in PaperSession
session = PaperSession(cash=Decimal("500000"), seed=11)
infy = InstrumentId("INFY", "NSE")
session.set_market_price(infy, Decimal("1500"))
session.advance_to("2023-11-14T09:30:00Z")
session.place_order(infy, "BUY", Decimal("100"), order_type="LIMIT", limit_price=Decimal("1500"))
session.advance_to("2023-11-14T09:31:00Z")

pre_equity = session.equity()
pre_pos_val = Decimal("100") * Decimal("1500")

# 2. Pure corporate-action invariant check: 1:1 bonus + 1:5 split
def apply_action(qty: Decimal, price: Decimal, ratio: Decimal) -> tuple[Decimal, Decimal]:
    return qty * ratio, price / ratio

q_bonus, p_bonus = apply_action(Decimal("100"), Decimal("1500"), Decimal("2"))
q_split, p_split = apply_action(q_bonus, p_bonus, Decimal("5"))

assert q_bonus * p_bonus == pre_pos_val, "1:1 bonus must conserve position value"
assert q_split * p_split == pre_pos_val, "1:5 split must conserve position value"

# 3. Rights issue TERP verification (1 new for 4 held at ₹1,000 when CMP = ₹1,500)
terp = (Decimal("4") * Decimal("1500") + Decimal("1") * Decimal("1000")) / Decimal("5")
wealth_pre_rights = Decimal("4") * Decimal("1500") + Decimal("1000")  # 4 shares + cash to subscribe
wealth_post_rights = Decimal("5") * terp
assert wealth_pre_rights == wealth_post_rights, "Subscribed rights must conserve total wealth"

print(f"PaperSession Equity:  ₹{pre_equity}")
print(f"Post 1:1 Bonus:       {q_bonus} shares @ ₹{p_bonus} = ₹{q_bonus * p_bonus:,}")
print(f"Post 1:5 Split:       {q_split} shares @ ₹{p_split} = ₹{q_split * p_split:,}")
print(f"Rights TERP (1:4):    ₹{terp:.2f} (Total Wealth Conserved: ₹{wealth_post_rights:,})")
```

### Expected Output
- `PaperSession Equity:  ₹500000` (cash + position value before fees).
- `Post 1:1 Bonus:       200 shares @ ₹750 = ₹150,000`
- `Post 1:5 Split:       1000 shares @ ₹150 = ₹150,000`
- `Rights TERP (1:4):    ₹1400.00 (Total Wealth Conserved: ₹7,000)`

### Perturbation Challenge
Predict before running:
1. If you hold `4` shares at `₹1,500` and **forget** to subscribe or sell your right in the `1:4 @ ₹1,000` rights issue, what exact rupee loss do you suffer when the stock adjusts to TERP (`₹1,400`)?
2. What happens to a `100`-share `PaperSession` position's equity if `INFY` goes ex-dividend by `₹30` (`set_market_price` moves `1500 -> 1470`) before the dividend cash is credited?
Verify both in Python.

### Hand-in Checklist
- [ ] All assertions pass using exact `Decimal` math.
- [ ] Verified wealth conservation across Bonus, Split, and Subscribed Rights.
- [ ] Computed exact dilution loss for an unexercised, unsold right.

---

## Practice Problems

1. **Waterfall Payout:** A firm has Secured Debt `₹200 Cr`, Unsecured Debt `₹100 Cr`, Preference Shares `₹50 Cr`, and liquidates for `₹260 Cr`. Compute the exact recovery (`₹ Cr` and `%`) for each tier, including Ordinary Equity.
2. **Dividend Yield vs. Face Value %:** A company with Face Value `₹2` and CMP `₹400` declares a `300%` dividend. Compute DPS in rupees and exact Dividend Yield.
3. **Free-Float Index:** An index contains Stock X (Full MCap `₹80,000 Cr`, Promoter holding `75%`) and Stock Y (Full MCap `₹40,000 Cr`, Promoter holding `25%`). Compute each stock's Free-Float MCap and index weight.
4. **Rights Issue TERP:** A stock trades at `₹800`. The company announces a `1:3` rights issue at `₹600`. Compute TERP and the theoretical value of 1 right per existing share.
5. **Banking Ratios:** A bank reports Interest Earned `₹2,200 Cr`, Interest Expended `₹1,400 Cr`, Average Earning Assets `₹20,000 Cr`, Gross Advances `₹15,000 Cr`, Gross NPA `₹750 Cr`, and Provisions `₹600 Cr`. Compute NIM, GNPA%, PCR%, and NNPA%.

### Solutions

1. Secured Debt: `₹200 Cr` (`100%`). Remainder `₹60 Cr` -> Unsecured Debt: `₹60 Cr` (`60.00%`). Preference Shares: `₹0 Cr` (`0%`). Ordinary Equity: `₹0 Cr`.
2. `300%` of `₹2` Face Value = `₹6.00` DPS. Dividend Yield = `6 / 400 = 1.50%`.
3. Stock X IWF = `25%` -> FF MCap = `₹20,000 Cr`. Stock Y IWF = `75%` -> FF MCap = `₹30,000 Cr`. Total FF = `₹50,000 Cr` -> Weights: **X = 40.00%, Y = 60.00%**.
4. `TERP = (3 * 800 + 1 * 600) / 4 = 3000 / 4 = ₹750.00`. Value of right per existing share = `800 - 750 = ₹50.00`.
5. `NIM = (2200 - 1400) / 20000 = 4.00%`. `GNPA = 750 / 15000 = 5.00%`. `PCR = 600 / 750 = 80.00%`. `NNPA = (750 - 600) / (15000 - 600) = 150 / 14400 = 1.04%`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. In a bankruptcy liquidation, who gets paid LAST? | Secured bondholders | Unsecured lenders | Preference shareholders | Ordinary shareholders | D |
| 2. How does NIFTY 50 weight its constituent stocks? | Equal weight | Share price | Full Market Cap | Free-Float Market Cap | D |
| 3. Which corporate action reduces a share's Face Value? | Bonus issue | Stock split | Interim dividend | Rights issue | B |
| 4. A 1:1 bonus issue immediately increases an investor's total wealth by: | `100%` | `50%` | `0%` | Face value | C |
| 5. Under India's T+1 cycle, to receive a dividend you must buy the stock: | On the Record Date | On the Ex-Date | At least 1 trading day before Ex-Date | On T+2 | C |
| 6. A higher CASA ratio primarily helps a bank achieve: | Higher GNPA | Lower cost of funds & stronger NIM | Lower CAR | Higher promoter holding | B |
| 7. Which metric measures a bank's capital shock-absorber relative to risk-weighted assets? | NIM | PCR | CAR / CRAR | EPS | C |

---

## Glossary

- **Book Value per Share (BVPS):** Accounting net worth (`Share Capital + Reserves`) divided by total shares outstanding.
- **CAR / CRAR (Capital Adequacy Ratio):** Ratio of a bank's regulatory capital (Tier 1 + Tier 2) to its Risk-Weighted Assets (RWA).
- **CASA Ratio:** Share of low-cost Current and Savings Account deposits in a bank's total deposits.
- **Ex-Date:** First trading day on which a stock trades *without* entitlement to an announced dividend, bonus, split, or rights issue.
- **Free-Float Market Cap:** Market value of shares readily available for public trading, excluding locked promoter/strategic holdings.
- **GNPA / NNPA:** Gross and Net (post-provision) Non-Performing Assets—loans overdue by 90+ days.
- **NIM (Net Interest Margin):** Net interest income divided by average interest-earning assets.
- **TERP (Theoretical Ex-Rights Price):** Expected share price immediately after a rights issue based on weighted average of old and newly subscribed shares.

**Next:** [1.4 — Debt Instruments: T-Bills, G-Secs, Bonds, Debentures & Hybrids](04-fixed-income-instruments.md)
