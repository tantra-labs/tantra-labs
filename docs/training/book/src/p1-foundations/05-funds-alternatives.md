# 1.5 — Mutual Funds, NAV, ETFs, REITs/InvITs & Alternative Assets

> **Part I — Foundations of Capital Markets & Instruments** | **Focus:** Pooled Investment Vehicles, NAV Mechanics, Fee Drag, ETF Arbitrage, Real Assets & Global Alternatives | **PLO:** PLO-1 (Market Foundations), PLO-4 (Portfolio Construction) | **Prerequisites:** [1.1 — Compounding & Decimal Math](01-math-compounding.md), [1.4 — Debt Instruments](04-fixed-income-instruments.md).

## Learning Objectives

- Explain how mutual funds operate (AMC, schemes, AUM, equity/debt/hybrid/ELSS, Direct vs. Regular plans, TER, exit loads) and quantify the long-term compounding damage of a `1%` expense-ratio gap.
- Compute exact Net Asset Value (NAV) from portfolio holdings and prove mathematically why comparing raw NAV levels across two funds is a fallacy.
- Contrast ETFs, Index Funds, and Active Funds—including the Authorized Participant (AP) creation/redemption arbitrage engine that anchors ETF prices to iNAV.
- Analyze REITs and InvITs as cash-flow distribution vehicles under SEBI's `90%` NDCF payout rule.
- Evaluate alternative asset classes—gold/SGBs, MCX commodities, international funds (with FX drag/tailwind), private equity/VC, and crypto—through a risk, liquidity, and volatility-drag lens.

---

## 1. Mutual Funds, Direct vs. Regular Plans & Expense-Ratio Compounding Drag

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine 10,000 neighbors each have `₹5,000` and want to own a diversified slice of India's top 50 companies, but none of them has time to research balance sheets every weekend. They pool their money (`₹5 Cr` total = **AUM**, Assets Under Management) into one giant glass vault managed by a licensed chef—the **AMC (Asset Management Company)**—inside a specific recipe called a **Scheme** (Equity, Debt, Hybrid, or tax-saving **ELSS** with a 3-year lock-in).

Every year, the AMC deducts a small percentage fee from the vault called the **Total Expense Ratio (TER)** (deducted silently in tiny `1/365`th daily slices before publishing the daily price!). If you leave too early (say within 1 year), some schemes also charge an **Exit Load** (e.g., `1%`) to protect remaining investors from forced selling costs.

Here is the silent wealth leak millions miss in India: every mutual fund scheme comes in two twins holding the **exact same stocks**:
- **Regular Plan:** Bought through a distributor/bank; includes an ongoing `~0.75%–1.25%` annual commission baked inside a higher TER.
- **Direct Plan:** Bought directly from the AMC/MF Central/direct platform; zero distributor commission, lower TER.

A `1.00%` yearly fee difference sounds microscopic—until you compound it for 20 years!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Net Annual Return   = Gross_Return - TER   (approx; exact daily: (1 + r_gross) * (1 - TER/365)^365 - 1)
Future Value        = P * (1 + r_net)^years
Fee Drag (₹)        = FV_direct - FV_regular
```

Let us compare `₹10,00,000` invested for `20` years in the exact same underlying equity portfolio earning `12.00%` gross return: Direct Plan (`TER = 0.50%`, net `11.50%`) vs. Regular Plan (`TER = 1.50%`, net `10.50%`).

```python
from decimal import Decimal, ROUND_HALF_UP

initial = Decimal("1000000")
years = 20
r_direct = Decimal("0.115")   # 12.0% gross - 0.5% TER
r_regular = Decimal("0.105")  # 12.0% gross - 1.5% TER

fv_direct = initial * ((Decimal("1") + r_direct) ** years)
fv_regular = initial * ((Decimal("1") + r_regular) ** years)
wealth_lost = fv_direct - fv_regular
pct_of_final_lost = (wealth_lost / fv_direct) * Decimal("100")

q2 = Decimal("0.01")
print(f"Direct Plan (20y):   ₹{fv_direct.quantize(q2, ROUND_HALF_UP):,}")
print(f"Regular Plan (20y):  ₹{fv_regular.quantize(q2, ROUND_HALF_UP):,}")
print(f"Lost to 1% Fee Drag: ₹{wealth_lost.quantize(q2, ROUND_HALF_UP):,} ({pct_of_final_lost.quantize(q2)}% of final wealth!)")
```

Outputs:
- `Direct Plan (20y):   ₹8,820,584.15`
- `Regular Plan (20y):  ₹7,366,234.84`
- `Lost to 1% Fee Drag: ₹1,454,349.31 (16.49% of final wealth!)`

A tiny `1%` yearly fee quietly ate **more than your entire original `₹10 lakh` investment**—`16.49%` of your final corpus!

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "A 1% higher expense ratio only costs me 1% of my money."** False! It compounds *against* you every single year on a growing base, costing `~16.5%` of ending wealth over 20 years and `~24%` over 30 years.
- **Nuance:** Paying a fee-only SEBI Registered Investment Advisor (RIA) or a great distributor who stops you from panic-selling at a `-30%` market bottom can be worth far more than `1%`. The trap is paying Regular-plan commissions blindly while receiving zero financial planning.

---

## 2. NAV Formula & the Raw-NAV Fallacy

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine two identical buckets of gold coins. Bucket A launched yesterday and was sliced into `1,000` tiny paper tickets priced at **`₹10`** each. Bucket B launched 20 years ago and was sliced into `20` big paper tickets priced at **`₹500`** each. Both buckets hold the exact same gold!

Now gold goes up `+10%`. Your `₹1,00,000` in Bucket A (`10,000` tickets @ `₹10 -> ₹11`) becomes **`₹1,10,000`**. Your `₹1,00,000` in Bucket B (`200` tickets @ `₹500 -> ₹550`) ALSO becomes **`₹1,10,000`**.

Yet millions of retail investors rush into brand-new NFOs (New Fund Offers) shouting, *"Buy it while the NAV is cheap at ₹10!"* **Raw NAV is NOT a valuation multiple!** It only reflects how long the fund has existed and whether it paid dividends.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
NAV = (Market_Value_of_Securities + Cash + Accrued_Income - Liabilities - Accrued_TER)
      / Total_Units_Outstanding
```

```python
from decimal import Decimal

# 1. Exact NAV calculation
mkt_val_assets = Decimal("5150000000")   # ₹515 Cr securities
cash_accrued = Decimal("50000000")       # ₹5 Cr cash + accrued dividends
liabilities = Decimal("200000000")       # ₹20 Cr pending payables + accrued TER
units_out = Decimal("100000000")         # 10 Cr units

nav = (mkt_val_assets + cash_accrued - liabilities) / units_out

# 2. Debunking the Raw NAV Fallacy (₹10 NFO vs ₹500 Veteran Fund)
invest = Decimal("100000")
underlying_return = Decimal("0.10")

end_low_nav = (invest / Decimal("10")) * (Decimal("10") * (Decimal("1") + underlying_return))
end_high_nav = (invest / Decimal("500")) * (Decimal("500") * (Decimal("1") + underlying_return))
assert end_low_nav == end_high_nav, "Raw NAV level has zero impact on percentage return"

print(f"Computed Fund NAV:  ₹{nav:.2f}")
print(f"₹10 NAV Fund End:   ₹{end_low_nav:,.2f} | ₹500 NAV Fund End: ₹{end_high_nav:,.2f}")
```

Outputs:
- `Computed Fund NAV:  ₹50.00`
- `₹10 NAV Fund End:   ₹110,000.00 | ₹500 NAV Fund End: ₹110,000.00`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "IDCW (Dividend) plans give me extra free income above Growth plans."** False! Just like stock dividends, when a mutual fund pays a `₹5` IDCW payout, its NAV drops immediately by `₹5`, and you owe income tax at your slab rate. In a **Growth** plan, profits compound tax-deferred until redemption.
- **Edge Case: Cutoff Timing & Side-Pocketing.** Mutual fund orders placed before `3:00 PM` IST (with funds realized by the AMC) receive that evening's closing NAV. In debt funds facing a credit default, SEBI allows **side-pocketing**—splitting the defaulted bond into a segregated portfolio so opportunistic buyers cannot dilute existing unitholders if recovery arrives later.

---

## 3. ETFs vs. Index Funds vs. Active Funds

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you want to own the NIFTY 50 index. You have two passive vehicles (and one active alternative):
- **Active Fund:** A human fund manager tries to *beat* NIFTY 50 by picking winners and avoiding losers—higher TER (`0.6%–1.5%`), risk of underperforming the benchmark.
- **Index Mutual Fund:** Automatically buys all 50 NIFTY stocks in exact free-float weights. Bought/sold once a day from the AMC at closing NAV; zero demat account required; tiny TER (`~0.15%–0.25%`).
- **ETF (Exchange-Traded Fund):** The exact same index basket, wrapped as a tradable share on NSE/BSE (e.g., NIFTYBEES) with live intraday bid/ask prices and ultra-low TER (`~0.04%–0.10%`).

What stops an ETF's exchange price from drifting wildly away from its true basket value (**iNAV**, Indicative NAV)? Enter **Authorized Participants (APs)**—specialized market makers who run the **Creation/Redemption Arbitrage Engine**:
- If ETF market price trades **above** iNAV (say `₹255` vs. `₹250` basket): APs buy the cheap `₹250` underlying stock basket, hand it to the AMC to **create** fresh ETF units, and sell them on NSE at `₹255`, pocketing risk-free profit while pushing the ETF price right back down to `₹250`!
- If ETF trades **below** iNAV (`₹245` vs. `₹250`): APs buy cheap ETF units on NSE, **redeem** them with the AMC for the `₹250` stock basket, and sell the stocks—pushing the ETF price back up to `₹250`!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
ETF Premium / Discount (%) = ((Market_Price - iNAV) / iNAV) * 100
Tracking Difference        = Fund_Return - Benchmark_TRI_Return
Tracking Error             = StdDev(Fund_Daily_Return - Benchmark_Daily_Return) * sqrt(252)
```

```python
from decimal import Decimal

inav = Decimal("250.00")
etf_ask = Decimal("252.50")     # Thinly traded ETF trading at a +1% premium!
creation_unit = Decimal("50000")
ap_costs = Decimal("15000")     # Brokerage + STT + creation fee

prem_pct = ((etf_ask - inav) / inav) * Decimal("100")
gross_arb = (etf_ask - inav) * creation_unit
net_arb = gross_arb - ap_costs

print(f"ETF Premium over iNAV: +{prem_pct:.2f}%")
print(f"AP Creation Arbitrage: Gross ₹{gross_arb:,.2f} -> Net Profit ₹{net_arb:,.2f}")
```

Outputs:
- `ETF Premium over iNAV: +1.00%`
- `AP Creation Arbitrage: Gross ₹125,000.00 -> Net Profit ₹110,000.00`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Trap: Illiquid Indian ETFs & Market Orders!** Unlike liquid US ETFs (SPY/QQQ), many niche Indian sectoral or international ETFs suffer wide bid-ask spreads (`0.5%–3.0%`) when APs step back or RBI overseas investment caps halt fresh unit creation! Buying a thinly traded ETF with a market order at a `+4%` premium wipes out 40 years of TER savings in one second. **Rule:** Always compare live Best Ask/Bid against live **iNAV** and use **Limit Orders**.

---

## 4. REITs, InvITs & Alternative Assets

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Beyond stocks and bonds live real and alternative assets that diversify a portfolio—each with distinct cash-flow plumbing:
- **REITs (Real Estate Investment Trusts) & InvITs (Infrastructure Investment Trusts):** Want rental income from Grade-A Bengaluru IT parks (REITs) or toll collections from national highways and power transmission lines (InvITs) without spending `₹50 Cr`? Buy listed REIT/InvIT units on NSE! Under SEBI rules, REITs and InvITs must pay out at least **`90%` of their Net Distributable Cash Flows (NDCF)** to unitholders—typically quarterly.
- **Gold & SGBs:** Gold pays zero cash flow (except SGB's `2.5%` sovereign coupon), but acts as crisis insurance and a hedge against rupee depreciation.
- **Commodities (MCX — Crude, Copper, Silver, Gold):** Traded via futures contracts; physical commodities have **storage costs** and no compounding earnings stream.
- **International Funds & FX Impact:** Buying the US S&P 500 from India exposes you to **two** variables simultaneously: (1) S&P 500 USD return and (2) USD/INR exchange rate movement! A weakening rupee gives Indian investors an FX tailwind; a strengthening rupee creates FX drag.
- **Private Equity / Venture Capital (PE/VC):** Buying unlisted private companies—illiquid for 7–10 years, early fees cause negative early returns (**J-curve**), and VC returns obey extreme **power laws** (one unicorn pays for nine failures).
- **Crypto Assets:** 24/7 global trading with massive volatility drag (remember Chapter 1.1: `-80%` drawdown requires `+400%` recovery!), thin liquidity during stress, exchange custody risk, and strict tax treatment in India (`30%` flat tax on gains, no loss set-off).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
REIT Distribution Yield = Annual_NDCF_per_Unit / Unit_Market_Price
Unhedged INR Return     = (1 + r_foreign_USD) * (FX_end / FX_start) - 1
```

```python
from decimal import Decimal

# 1. REIT NDCF yield check
reit_price = Decimal("350")
annual_ndcf = Decimal("24.50")  # split across interest, dividend, return of capital
reit_yield = (annual_ndcf / reit_price) * Decimal("100")

# 2. Unhedged International Equity: S&P 500 +10% in USD under two FX paths
sp500_usd = Decimal("0.10")
fx_start = Decimal("80.00")

for label, fx_end in [("INR weakens (80 -> 84)", Decimal("84.00")), ("INR strengthens (80 -> 76)", Decimal("76.00"))]:
    inr_ret = ((Decimal("1") + sp500_usd) * (fx_end / fx_start)) - Decimal("1")
    print(f"{label:28s} -> INR Return: {(inr_ret * Decimal('100')):.2f}%")

print(f"REIT Annual Distribution Yield: {reit_yield:.2f}%")
```

Outputs:
- `INR weakens (80 -> 84)       -> INR Return: 15.50%`
- `INR strengthens (80 -> 76)   -> INR Return: 4.50%`
- `REIT Annual Distribution Yield: 7.00%`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "REITs are fixed-income bonds with higher yield."** False! REIT distributions fluctuate with office occupancy, lease renewals, and borrowing costs—AND REIT unit prices drop when interest rates jump (competing against G-Sec yields). Also check the **NDCF tax split**: interest is taxed at slab rate, certain dividends are exempt, and return-of-capital reduces your cost basis!
- **Trap: Ignoring Currency Risk in Global Funds.** Investors often attribute `5%` annual rupee depreciation to "US tech superiority"—always decompose global returns into `Local Asset Return` vs. `FX Return`.

---

## Step 4: The Feynman Blank-Page Checkpoint

Put the book away and teach these four mechanisms cleanly from memory:

1. Prove with a quick mental example why a `₹10` NAV mutual fund is **not** cheaper than a `₹500` NAV mutual fund holding the same portfolio.
2. Explain how an **Authorized Participant (AP)** earns arbitrage profit when an ETF trades above its iNAV—and why that arbitrage protects retail investors.
3. Explain why a `1.00%` TER gap between Direct and Regular plans eats far more than `1%` of your final retirement wealth over 20 years.
4. Show how an Indian investor in a US S&P 500 fund can earn `+15.5%` in INR when the S&P 500 only rose `+10%` in USD.

```text
  [ ETF Market Price > iNAV ]
               |
               v
  [ AP Buys Underlying Stock Basket ] ---> [ Delivers Basket to AMC ]
               |                                      |
               |                             (AMC Creates New ETF Units)
               v                                      v
  [ Underlying Prices Edge Up ]           [ AP Sells ETF Units on NSE ]
               |                                      |
               +-------> [ ETF Price Converges Back to iNAV ] <-------+
```

---

## Tantra Verification Lab

### Lab Goal
Simulate two identical mutual funds tracking Tantra's synthetic NIFTY 50 series over 250 trading days: a **Direct Index Fund** (starting NAV `₹500`, TER `0.20%`) and a **Regular Plan** (starting NAV `₹10`, TER `1.45%`). Prove simultaneously that (a) raw NAV starting price does not matter, and (b) daily TER accrual steadily creates tracking difference. Reference scripts: `tantra-examples/examples/storage/03_import_amfi_nav.py` and `tantra-examples/examples/mutual_funds/01_fetch_nav.py`.

### Verified Python Code

```python
from decimal import Decimal
from tantra_examples import SampleInstruments, synthetic_bars
from tantra.quant import returns, mean, std_dev

# 1. Load 250 daily bars of synthetic NIFTY 50
bars = synthetic_bars(
    SampleInstruments.NIFTY50,
    days=250,
    seed=42,
    base_price_paise=24_000,
)
closes = [Decimal(str(b.close)) for b in bars]
idx_rets = [Decimal(str(r)) for r in returns(closes)]

# 2. Simulate Direct Plan (Start NAV ₹500, TER 0.20%) vs Regular Plan (Start NAV ₹10, TER 1.45%)
def simulate_nav(start_nav: Decimal, annual_ter: Decimal, daily_rets: list[Decimal]) -> list[Decimal]:
    daily_fee = annual_ter / Decimal("250")
    navs = [start_nav]
    for r in daily_rets:
        next_nav = navs[-1] * (Decimal("1") + r) * (Decimal("1") - daily_fee)
        navs.append(next_nav)
    return navs

nav_direct = simulate_nav(Decimal("500"), Decimal("0.0020"), idx_rets)
nav_regular = simulate_nav(Decimal("10"), Decimal("0.0145"), idx_rets)
nav_zero_fee_10 = simulate_nav(Decimal("10"), Decimal("0.0020"), idx_rets)

ret_idx = (closes[-1] / closes[0]) - Decimal("1")
ret_direct = (nav_direct[-1] / nav_direct[0]) - Decimal("1")
ret_regular = (nav_regular[-1] / nav_regular[0]) - Decimal("1")
ret_low_nav_same_ter = (nav_zero_fee_10[-1] / nav_zero_fee_10[0]) - Decimal("1")

# 3. Verify Raw NAV Fallacy: ₹500 NAV and ₹10 NAV with identical TER yield IDENTICAL return!
assert abs(ret_direct - ret_low_nav_same_ter) < Decimal("1e-12"), "Raw NAV level cannot change returns"

diff_bps = (ret_direct - ret_regular) * Decimal("10000")
print(f"Benchmark Total Return:  {ret_idx * Decimal('100'):.2f}%")
print(f"Direct (₹500, 0.20%):    {ret_direct * Decimal('100'):.2f}% (End NAV: ₹{nav_direct[-1]:.2f})")
print(f"Direct (₹10,  0.20%):    {ret_low_nav_same_ter * Decimal('100'):.2f}% (End NAV: ₹{nav_zero_fee_10[-1]:.2f})")
print(f"Regular (₹10, 1.45%):    {ret_regular * Decimal('100'):.2f}% (End NAV: ₹{nav_regular[-1]:.2f})")
print(f"1-Year TER Drag Gap:     {diff_bps:.1f} bps | Daily Index Vol: {Decimal(str(std_dev(idx_rets))) * Decimal('10000'):.1f} bps")
```

### Expected Output
- `Direct (₹500, 0.20%)` and `Direct (₹10, 0.20%)` return the **exact same percentage** to 12+ decimal places, proving the raw NAV fallacy experimentally.
- `Regular (₹10, 1.45%)` lags `Direct` by roughly `~125 bps` (scaled by benchmark growth) over a single year.

### Perturbation Challenge
Predict before running:
1. If you inject a `1.00%` exit load on the Regular plan at Day 250 (`nav_regular[-1] * Decimal("0.99")`), how many extra bps of return disappear?
2. If you stretch the simulation to `days=1250` (5 trading years), does the Direct vs. Regular rupee gap on a `₹10,00,000` investment stay `5x` the 1-year gap or grow *more* than `5x`?
Modify the script and verify your prediction.

### Hand-in Checklist
- [ ] Zero floats used; exact `Decimal` NAV simulation passes the raw-NAV invariance assertion.
- [ ] Computed exact tracking difference in bps between Direct and Regular plans.
- [ ] Verified exit-load and multi-year compounding impact.

---

## Practice Problems

1. **NAV Computation:** A mutual fund holds `₹840 Cr` in equities, `₹10 Cr` in TREPS cash, and owes `₹5 Cr` in payables and accrued TER. There are `15 Cr` units outstanding. Calculate exact NAV per unit.
2. **Exit Load Trap:** You invest `₹2,00,000` in an equity fund at NAV `₹100`. Nine months later, NAV is `₹110` and you redeem all units, triggering a `1.00%` exit load. What exact cash lands in your bank account (before tax)?
3. **ETF Premium Risk:** An international ETF has an iNAV of `₹120.00`, but because of an overseas investment cap halting new creation, it trades on NSE at `₹129.60`. What percentage premium are buyers overpaying?
4. **FX Tailwind / Headwind:** A US Nasdaq ETF falls `-5.00%` in USD over a year, while USD/INR rises from `₹80.00` to `₹86.00`. What is the exact unhedged INR return for an Indian investor?
5. **REIT Cash Flow:** A listed Indian REIT trades at `₹400` and generates `₹36.00` per unit in annual NDCF. If it distributes the SEBI minimum (`90%`), what is its minimum annual distribution per unit and distribution yield?

### Solutions

1. `NAV = (840 + 10 - 5) / 15 = 845 / 15 = ₹56.33` (`56.3333...`).
2. Units = `200000 / 100 = 2,000`. Gross redemption = `2000 * 110 = ₹2,20,000`. Less `1%` exit load (`₹2,200`) = **`₹2,17,800.00`**.
3. Premium = `(129.60 - 120.00) / 120.00 = 9.60 / 120.00 = +8.00%`.
4. FX factor = `86 / 80 = 1.075` (`+7.5%`). Total INR return = `(0.95 * 1.075) - 1 = 1.02125 - 1 = +2.13%` (currency depreciation turned a USD loss into a positive INR gain!).
5. Minimum distribution = `36.00 * 0.90 = ₹32.40/unit`. Yield = `32.40 / 400 = 8.10%`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. What is the sole difference between a Direct Plan and Regular Plan of the same mutual fund scheme? | Different stocks | Different fund manager | Distributor commission inside TER | Different lock-in period | C |
| 2. A fund with NAV `₹15` versus an identical-portfolio fund with NAV `₹300` is: | 20x cheaper | Identical in future % return | Guaranteed higher dividends | Safer in crashes | B |
| 3. Which participant keeps an ETF's exchange price tightly aligned with its iNAV? | Retail SIP investors | Authorized Participants (APs) | Credit rating agencies | Depositories | B |
| 4. What minimum share of Net Distributable Cash Flows (NDCF) must Indian REITs and InvITs distribute? | `50%` | `75%` | `90%` | `100%` | C |
| 5. Which mutual fund category carries a mandatory 3-year lock-in in India? | Liquid Fund | Overnight Fund | ELSS | Arbitrage Fund | C |
| 6. If the US S&P 500 rises `+8%` in USD and the INR appreciates by `-4%` against USD, an unhedged Indian investor earns approximately: | `+12%` | `+3.7%` | `-12%` | `+8%` | B |
| 7. Which metric measures the standard deviation of daily return differences between an index fund and its benchmark? | Expense Ratio | Exit Load | Tracking Error | Sharpe Ratio | C |

---

## Glossary

- **AMC (Asset Management Company):** Regulated firm that pools investor capital into mutual fund schemes and manages investments for a TER fee.
- **AUM (Assets Under Management):** Total market value of all investments managed inside a scheme or AMC.
- **Authorized Participant (AP):** Institutional market maker permitted to create and redeem ETF units directly with the AMC in large creation-unit blocks.
- **iNAV (Indicative Net Asset Value):** Real-time intraday estimate of an ETF's fair per-unit value based on live prices of its underlying basket.
- **NAV (Net Asset Value):** Per-unit book value of a mutual fund's net assets (`(Assets - Liabilities) / Units`).
- **REIT / InvIT:** Listed trusts owning income-generating commercial real estate (REIT) or infrastructure assets (InvIT), mandated to distribute `>=90%` of NDCF.
- **TER (Total Expense Ratio):** Annualized percentage fee deducted daily from a fund's assets to cover management, administration, and (in Regular plans) distribution.
- **Tracking Difference / Tracking Error:** Mean gap (difference) and volatility of the gap (error) between a passive fund's return and its benchmark's Total Return Index.

**Next:** [1.6 — Derivatives & Short-Selling Vehicles (Futures, Options, Swaps & SLBM)](06-derivatives-shorting-overview.md)
