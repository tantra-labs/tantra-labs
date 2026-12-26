# 3.2 — Ratios, Step-Wise DuPont, ROIC & Earnings Quality

> **Part III: Fundamental Analysis, Valuation & Financial Modeling** | **Focus:** Financial Ratios, 3-Step & 5-Step DuPont, ROIC vs. WACC, Valuation Multiples & Accruals Quality  
> **Program Learning Outcome (PLO):** Diagnose liquidity, solvency, efficiency, and profitability with exact ratio engines, decompose ROE to separate quality from leverage, evaluate value creation via `ROIC - WACC`, and screen out low-quality accrual earnings.  
> **Prerequisites:** [3.1 — The Three Financial Statements, Annual Reports & Forensic Red Flags](01-financial-statements.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Compute and interpret **Liquidity** (Current, Quick), **Solvency** (Debt/Equity, Net Debt/EBITDA, Interest Coverage), and **Efficiency** (DSO, DIO, DPO, Cash Conversion Cycle, Asset Turnover) ratios.
2. Perform **3-Step and 5-Step DuPont Decompositions** to distinguish genuine operational excellence from dangerous debt-juiced ROE.
3. Calculate **ROIC (Return on Invested Capital)** and **EVA (Economic Value Added)**, proving mathematically why growth *destroys* shareholder value whenever `ROIC < WACC`.
4. Benchmark stocks across peers using core **Valuation Multiples** (P/E, PEG, P/B, EV/EBITDA, Dividend Yield, FCF Yield) while respecting capital-structure consistency.
5. Measure **Earnings Quality** using the **Sloan Accruals Ratio** and explain why high-accrual earnings systematically mean-revert.

---

## 1. Liquidity, Solvency & Efficiency: The Operational Health Dashboard

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Raw financial numbers are meaningless without scale: ₹100 Cr of profit is sensational for a ₹500 Cr company and dismal for a ₹50,000 Cr giant. **Financial ratios** turn raw numbers into vital signs, just like a doctor checks pulse, blood pressure, and cholesterol:

- **Liquidity** asks: *"Can this business pay next month's bills without panicking?"*
- **Solvency** asks: *"Can it survive a two-year recession without the bank seizing the keys?"*
- **Efficiency** asks: *"How fast does a rupee spent on raw materials travel through the factory and return as cash in the register?"* That round-trip time is the **Cash Conversion Cycle (CCC)**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Liquidity:
    Current Ratio     = Current Assets / Current Liabilities
    Quick Ratio       = (Current Assets - Inventory) / Current Liabilities

Solvency:
    Debt / Equity     = Total Debt / Shareholders' Equity
    Net Debt / EBITDA = (Total Debt - Cash) / EBITDA
    Interest Coverage = EBIT / Interest Expense

Efficiency (365-Day Convention):
    DSO (Debtor Days)    = (Trade Receivables / Revenue) * 365
    DIO (Inventory Days) = (Inventory / COGS) * 365
    DPO (Payable Days)   = (Trade Payables / COGS) * 365
    Cash Conversion Cycle (CCC) = DSO + DIO - DPO
    Asset Turnover       = Revenue / Total Assets
```

Let us compute the full operational dashboard for **Sahyadri Consumer Foods Ltd.** (₹ Cr):

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

revenue = Decimal("1200.00")
cogs = Decimal("720.00")
ebitda = Decimal("240.00")
ebit = Decimal("195.00")
interest = Decimal("25.00")

cash = Decimal("90.00")
receivables = Decimal("120.00")
inventory = Decimal("150.00")
current_assets = cash + receivables + inventory

payables = Decimal("140.00")
st_debt = Decimal("40.00")
other_cl = Decimal("20.00")
current_liab = payables + st_debt + other_cl

lt_debt = Decimal("250.00")
total_debt = st_debt + lt_debt
net_debt = total_debt - cash
equity = Decimal("500.00")
total_assets = Decimal("950.00")
days = Decimal("365")

current_ratio = current_assets / current_liab
quick_ratio = (current_assets - inventory) / current_liab
debt_to_equity = total_debt / equity
net_debt_ebitda = net_debt / ebitda
icr = ebit / interest

dso = (receivables / revenue) * days
dio = (inventory / cogs) * days
dpo = (payables / cogs) * days
ccc = dso + dio - dpo
asset_turnover = revenue / total_assets

print(f"Liquidity  | Current: {q2(current_ratio)}x | Quick: {q2(quick_ratio)}x")
print(f"Solvency   | D/E: {q2(debt_to_equity)}x | Net Debt/EBITDA: {q2(net_debt_ebitda)}x | ICR: {q2(icr)}x")
print(f"Efficiency | DSO: {q2(dso)}d | DIO: {q2(dio)}d | DPO: {q2(dpo)}d | CCC: {q2(ccc)}d | Asset Turn: {q2(asset_turnover)}x")
```

Output:

```text
Liquidity  | Current: 1.80x | Quick: 1.05x
Solvency   | D/E: 0.58x | Net Debt/EBITDA: 0.83x | ICR: 7.80x
Efficiency | DSO: 36.50d | DIO: 76.04d | DPO: 70.97d | CCC: 41.57d | Asset Turn: 1.26x
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Flow vs. Stock mismatch:** Revenue and COGS are full-year *flows*, whereas Receivables, Inventory, and Assets are year-end *stocks*. For rapidly growing or seasonal firms, use **average** `(Beginning + Ending) / 2` balance-sheet items to avoid distorted denominators.
- **Banks & NBFCs break standard ratios:** Never compute Current Ratio, Net Debt/EBITDA, or D/E on a bank — deposits *are* a bank's raw material. Financials use Capital Adequacy (CAR), Net Interest Margin (NIM), GNPA/NNPA, and CASA ratio instead.
- **High Current Ratio can hide rot:** A Current Ratio of `3.5x` looks "safe" until you discover 75% of Current Assets is unsold, obsolete inventory nobody wants to buy. Always check the **Quick Ratio** alongside DIO trends.

---

## 2. Profitability & Step-Wise DuPont Decomposition (3-Step & 5-Step)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

**Return on Equity (ROE)** tells you how many rupees of profit a business earns for every ₹100 of shareholders' money. Novice investors sort a screener by `ROE > 20%` and buy blindly. That is like buying a car solely because it hit 200 km/h — without asking whether it has a Formula-1 engine or is falling off a cliff!

In the 1920s, the DuPont Corporation realized ROE can be algebraically factored into its **true mechanical drivers**. There are only three ways to raise ROE:

1. **Charge higher margins** (pricing power / brand moat),
2. **Turn assets faster** (operational velocity / lean factories), or
3. **Pile on debt** (financial leverage — great in booms, fatal in downturns).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
3-Step DuPont Identity:
    ROE = (PAT / Revenue)  *  (Revenue / Assets)  *  (Assets / Equity)
        =   Net Margin     *    Asset Turnover    *   Equity Multiplier

5-Step DuPont Identity (Separating Tax & Financing Drag from Core Operations):
    ROE = (PAT / EBT)  *  (EBT / EBIT)  *  (EBIT / Revenue)  *  (Revenue / Assets)  *  (Assets / Equity)
        =  Tax Burden  * Interest Burden * Operating Margin  *    Asset Turnover    *   Equity Multiplier
```

Watch two companies — **Alpha Brands** and **Beta Leveraged Steel** — both reporting an identical **`24.00%` ROE**:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def dupont_5step(name: str, rev: Decimal, ebit: Decimal, ebt: Decimal, pat: Decimal,
                 assets: Decimal, equity: Decimal) -> None:
    tax_burden = pat / ebt
    int_burden = ebt / ebit
    op_margin = ebit / rev
    net_margin = pat / rev
    asset_turn = rev / assets
    eq_mult = assets / equity

    roe_3 = net_margin * asset_turn * eq_mult
    roe_5 = tax_burden * int_burden * op_margin * asset_turn * eq_mult
    roe_direct = pat / equity

    assert q2(roe_3 * Decimal("100")) == q2(roe_direct * Decimal("100"))
    assert q2(roe_5 * Decimal("100")) == q2(roe_direct * Decimal("100"))

    pct = Decimal("100")
    print(f"--- {name} (ROE = {q2(roe_direct * pct)}%, ROA = {q2((pat / assets) * pct)}%) ---")
    print(f"  3-Step | Net Margin: {q2(net_margin * pct)}% | Asset Turn: {q2(asset_turn)}x | Eq Mult: {q2(eq_mult)}x")
    print(f"  5-Step | Tax Burden: {q2(tax_burden)} | Int Burden: {q2(int_burden)} | Op Margin: {q2(op_margin * pct)}%")

dupont_5step("Alpha Brands (Quality)", Decimal("1000"), Decimal("210"), Decimal("200"),
             Decimal("150"), Decimal("750"), Decimal("625"))
dupont_5step("Beta Steel (Debt-Juiced)", Decimal("2000"), Decimal("160"), Decimal("80"),
             Decimal("60"), Decimal("2000"), Decimal("250"))
```

Output:

```text
--- Alpha Brands (Quality) (ROE = 24.00%, ROA = 20.00%) ---
  3-Step | Net Margin: 15.00% | Asset Turn: 1.33x | Eq Mult: 1.20x
  5-Step | Tax Burden: 0.75 | Int Burden: 0.95 | Op Margin: 21.00%
--- Beta Steel (Debt-Juiced) (ROE = 24.00%, ROA = 3.00%) ---
  3-Step | Net Margin: 3.00% | Asset Turn: 1.00x | Eq Mult: 8.00x
  5-Step | Tax Burden: 0.75 | Int Burden: 0.50 | Op Margin: 8.00%
```

Look at what 5-Step DuPont just uncovered: **Alpha Brands** generates `24%` ROE from a `21%` operating margin, `0.95` interest burden, and virtually no debt (`1.20x` equity multiplier). **Beta Steel** has a razor-thin `8%` operating margin, half of its EBIT is devoured by interest (`Interest Burden = 0.50`), and its `24%` ROE is manufactured purely through `8.00x` financial leverage! One 10% drop in steel prices wipes out Beta's equity.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Buyback-induced tiny equity:** Aggressive share buybacks (common in US tech like Apple or McDonald's) shrink Book Equity toward zero or negative, making ROE mathematically infinite or negative even though the business is extraordinarily healthy. Always pair ROE with **ROIC**.
- **Tax-holiday illusions:** A high `Tax Burden` (`PAT / EBT ≈ 1.00`) from temporary SEZ tax exemptions makes ROE look artificially strong until the tax holiday expires and PAT falls 25% overnight.

---

## 3. ROIC vs. WACC & Economic Value Added (EVA)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose your uncle lends you ₹1,000 at **12% interest** (your cost of capital, **WACC**). You use it to open a lemonade stand:

- If the stand earns **20% after tax (ROIC = 20%)**, you pocket an **8% spread** on every rupee invested. The bigger you grow the stand, the richer you become!
- If the stand earns only **8% after tax (ROIC = 8%)**, you *lose* **4% on every rupee** compared to what capital costs. If you celebrate "doubling revenue" by borrowing another ₹1,000 to open a second 8%-return stand, you are **growing yourself straight into poverty**.

This is the single most important law of corporate finance: **growth creates value ONLY when `ROIC > WACC`. When `ROIC < WACC`, growth destroys value.**

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
NOPAT (Net Operating Profit After Tax) = EBIT * (1 - Effective Tax Rate)

Invested Capital (Financing Approach)  = Total Debt + Total Equity - Excess Cash
Invested Capital (Operating Approach)  = Operating Working Capital + Net PPE + Operating Intangibles

ROIC = NOPAT / Invested Capital

Economic Value Added (EVA) = (ROIC - WACC) * Invested Capital
                           = NOPAT - (WACC * Invested Capital)
```

Let us compare two firms with ₹1,000 Cr of Invested Capital and a `12.00%` WACC that both reinvest ₹200 Cr for growth:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

wacc = Decimal("0.12")
ic_base = Decimal("1000.00")
new_reinvestment = Decimal("200.00")

for label, roic in [("Value Compounder (ROIC 20%)", Decimal("0.20")),
                    ("Value Destroyer  (ROIC 8%)",  Decimal("0.08"))]:
    nopat_base = ic_base * roic
    eva_base = (roic - wacc) * ic_base

    inc_nopat = new_reinvestment * roic
    inc_capital_charge = new_reinvestment * wacc
    inc_eva = inc_nopat - inc_capital_charge
    total_eva_after = eva_base + inc_eva

    print(f"{label}:")
    print(f"  Base NOPAT: ₹{q2(nopat_base)} Cr | Base EVA: ₹{q2(eva_base)} Cr")
    print(f"  +₹200 Cr Growth -> Incremental NOPAT: ₹{q2(inc_nopat)} Cr vs Charge: ₹{q2(inc_capital_charge)} Cr")
    print(f"  Incremental EVA: ₹{q2(inc_eva)} Cr | Post-Growth Total EVA: ₹{q2(total_eva_after)} Cr")
```

Output:

```text
Value Compounder (ROIC 20%):
  Base NOPAT: ₹200.00 Cr | Base EVA: ₹80.00 Cr
  +₹200 Cr Growth -> Incremental NOPAT: ₹40.00 Cr vs Charge: ₹24.00 Cr
  Incremental EVA: ₹16.00 Cr | Post-Growth Total EVA: ₹96.00 Cr
Value Destroyer  (ROIC 8%):
  Base NOPAT: ₹80.00 Cr | Base EVA: ₹-40.00 Cr
  +₹200 Cr Growth -> Incremental NOPAT: ₹16.00 Cr vs Charge: ₹24.00 Cr
  Incremental EVA: ₹-8.00 Cr | Post-Growth Total EVA: ₹-48.00 Cr
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **ROIC vs. ROIIC (Incremental ROIC):** A legacy company might show a respectable `18%` historical ROIC on old depreciated factories, while new expansion projects earn only `7%`. Track **Incremental ROIC = `ΔNOPAT / ΔInvested Capital`** to see where the *next* rupee is going.
- **Goodwill in Invested Capital:** Compute ROIC both *excluding goodwill* (measures the core operating economics of the underlying business) and *including goodwill* (measures whether management allocates capital wisely on acquisitions).

---

## 4. Valuation Multiples & Peer Benchmarking

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine shopping for apartments in Bengaluru. One flat costs ₹2 Cr and another costs ₹1.2 Cr. Is the ₹1.2 Cr flat "cheaper"? Not if it is half the square footage! You normalize price by size (**price per square foot**). In equities, **valuation multiples** normalize a stock's price by earnings, book value, EBITDA, dividends, or free cash flow so you can compare apples to apples across peers.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

**The Golden Rule of Multiples (Numerator-Denominator Consistency):**
- Equity numerator (**Price** or **Market Cap**) MUST pair with an equity denominator (**EPS, PAT, Book Value, FCFE, Dividends**).
- Enterprise numerator (**EV = Market Cap + Debt − Cash**) MUST pair with a firm-wide pre-debt denominator (**Revenue, EBITDA, EBIT, FCFF**). Never compute `Market Cap / EBITDA`!

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

price = Decimal("450.00")
shares = Decimal("10.00")          # Crore
mcap = price * shares              # ₹4500.00 Cr

pat = Decimal("180.00")
eps = pat / shares                 # ₹18.00
eps_growth_pct = Decimal("20.00")  # Expected 3-Yr CAGR %
book_value = Decimal("1125.00")
bvps = book_value / shares         # ₹112.50

debt = Decimal("600.00")
cash = Decimal("300.00")
ev = mcap + debt - cash            # ₹4800.00 Cr
ebitda = Decimal("320.00")
dps = Decimal("9.00")
fcf = Decimal("157.50")

pe = price / eps
peg = pe / eps_growth_pct
pb = price / bvps
ev_ebitda = ev / ebitda
div_yield = (dps / price) * Decimal("100")
fcf_yield = (fcf / mcap) * Decimal("100")

print(f"Market Cap: ₹{q2(mcap)} Cr | EV: ₹{q2(ev)} Cr")
print(f"P/E: {q2(pe)}x | PEG: {q2(peg)} | P/B: {q2(pb)}x | EV/EBITDA: {q2(ev_ebitda)}x")
print(f"Dividend Yield: {q2(div_yield)}% | FCF Yield: {q2(fcf_yield)}%")
```

Output:

```text
Market Cap: ₹4500.00 Cr | EV: ₹4800.00 Cr
P/E: 25.00x | PEG: 1.25 | P/B: 4.00x | EV/EBITDA: 15.00x
Dividend Yield: 2.00% | FCF Yield: 3.50%
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **The Cyclical Low-P/E Trap:** Commodity stocks (metals, shipping, sugar) look *cheapest* (`P/E = 4x`) at the absolute **peak** of the earnings cycle right before profits collapse, and look *most expensive* (`P/E = 50x`) at the **bottom** right before profits rebound. Use **P/B** or **EV/Normalized Mid-Cycle EBITDA** for cyclicals.
- **High Dividend Yield Trap:** A `10%` dividend yield often means the stock price just crashed 50% because the market expects the dividend to be cut next quarter. Always verify `FCF > Dividends Paid`.

---

## 5. Earnings Quality & The Sloan Accruals Anomaly

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Every rupee of accounting profit consists of two parts: **Cash Profit** (real rupees already in the bank) and **Accruals** (accounting promises — like unpaid receivables or unexpensed inventory build-up). In 1996, accounting professor Richard Sloan proved across decades of stock-market data that **cash earnings persist into next year, while accrual earnings evaporate**. Investors who blindly price high-accrual earnings the same as cash earnings get blindsided when accruals mean-revert.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Cash-Flow Accruals   = Net Income (PAT) - Cash Flow from Operations (CFO)
Sloan Accruals Ratio = (Net Income - CFO) / Average Total Assets

Interpretation:
    Ratio < 0%    => Cash exceeds reported profit (conservative, high earnings quality)
    0% to +5%     => Normal growing business
    Ratio > +8%   => Accrual-heavy warning; inspect receivables, inventory & capitalization
```

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

avg_assets = Decimal("1200.00")

for name, pat, cfo in [
    ("Firm X (Cash-Backed Quality)", Decimal("120.00"), Decimal("156.00")),
    ("Firm Y (Accrual-Heavy Risk)",  Decimal("120.00"), Decimal("12.00")),
]:
    accruals = pat - cfo
    ratio_pct = (accruals / avg_assets) * Decimal("100")
    quality = "HIGH_QUALITY" if ratio_pct <= Decimal("2.00") else "LOW_QUALITY_WARNING"
    print(f"{name}: Accruals = ₹{q2(accruals)} Cr | Sloan Ratio = {q2(ratio_pct)}% -> {quality}")
```

Output:

```text
Firm X (Cash-Backed Quality): Accruals = ₹-36.00 Cr | Sloan Ratio = -3.00% -> HIGH_QUALITY
Firm Y (Accrual-Heavy Risk): Accruals = ₹108.00 Cr | Sloan Ratio = 9.00% -> LOW_QUALITY_WARNING
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Hyper-growth working capital:** A genuine high-growth business scaling from ₹100 Cr to ₹200 Cr of revenue legitimately needs more inventory and receivables, producing temporarily positive accruals. Always check whether **DSO and DIO are stable** (healthy scaling) or **exploding** (stuffing/deterioration).

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and explain these four ideas from first principles:

1. **How can two companies both report `24%` ROE while one is a compounding gem and the other is a leveraged time bomb?**
2. **Walk through the exact algebra proving why a company with `ROIC = 8%` and `WACC = 12%` makes shareholders *poorer* every time it reinvests profits to grow.**
3. **Why is `Market Cap / EBITDA` an invalid valuation multiple?**
4. **In plain English, what does a `-3%` Sloan Accruals Ratio mean compared to a `+9%` Sloan Accruals Ratio?**

### Causal Map: The Value Creation Engine

```text
Operating Efficiency (Margins + Turnover)
        |
        v
   ROIC vs WACC  --------> If ROIC > WACC: Growth multiplies Intrinsic Value (+EVA)
        |                  If ROIC < WACC: Growth destroys Intrinsic Value (-EVA)
        +---> Paired with Low Accruals (CFO >= PAT) & Low Leverage (Eq Mult)
        |
        v
  Justified Premium Valuation Multiple (P/E, P/B, EV/EBITDA)
```

---

## Tantra Verification Lab

### Lab Goal

Build an exact-`Decimal` **Quality-Value-Momentum (QVM) Fundamental Scorer** combining 5-Step DuPont, `ROIC - WACC` spread, EV/EBITDA, and Sloan Accruals, linked directly to Tantra's screener framework (inspect `tantra-examples/examples/screening/01_multibagger_screener.py`, `tantra-examples/examples/screening/03_dividend_yield_screener.py`, and `tantra-examples/examples/screening/11_qvm_buckets.py`).

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.screener import load_catalog

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def score_company(
    ticker: str,
    rev: Decimal,
    ebit: Decimal,
    pat: Decimal,
    cfo: Decimal,
    assets: Decimal,
    equity: Decimal,
    invested_cap: Decimal,
    wacc: Decimal,
    tax_rate: Decimal,
) -> dict[str, object]:
    nopat = ebit * (Decimal("1") - tax_rate)
    roic = nopat / invested_cap
    spread = roic - wacc
    roe = pat / equity
    eq_mult = assets / equity
    accruals_ratio = (pat - cfo) / assets

    quality_pass = (
        spread > Decimal("0.03")
        and eq_mult < Decimal("2.50")
        and accruals_ratio < Decimal("0.05")
    )
    return {
        "ticker": ticker,
        "roe_pct": q2(roe * Decimal("100")),
        "roic_pct": q2(roic * Decimal("100")),
        "eva_spread_pct": q2(spread * Decimal("100")),
        "eq_mult": q2(eq_mult),
        "sloan_accruals_pct": q2(accruals_ratio * Decimal("100")),
        "bucket": "HIGH_QUALITY_COMPOUNDER" if quality_pass else "AVOID_OR_DEEP_VALUE_ONLY",
    }

catalog = load_catalog()
print(f"Tantra Screener Catalog Active: {len(catalog.metrics)} metrics available.")

universe = [
    ("ALPHA", Decimal("1000"), Decimal("210"), Decimal("150"), Decimal("165"),
     Decimal("750"), Decimal("625"), Decimal("700"), Decimal("0.12"), Decimal("0.25")),
    ("BETA",  Decimal("2000"), Decimal("160"), Decimal("60"),  Decimal("10"),
     Decimal("2000"), Decimal("250"), Decimal("1600"), Decimal("0.12"), Decimal("0.25")),
]

for row in universe:
    print(score_company(*row))
```

### Expected Output

```text
Tantra Screener Catalog Active: <N> metrics available.
{'ticker': 'ALPHA', 'roe_pct': Decimal('24.00'), 'roic_pct': Decimal('22.50'), 'eva_spread_pct': Decimal('10.50'), 'eq_mult': Decimal('1.20'), 'sloan_accruals_pct': Decimal('-2.00'), 'bucket': 'HIGH_QUALITY_COMPOUNDER'}
{'ticker': 'BETA', 'roe_pct': Decimal('24.00'), 'roic_pct': Decimal('7.50'), 'eva_spread_pct': Decimal('-4.50'), 'eq_mult': Decimal('8.00'), 'sloan_accruals_pct': Decimal('2.50'), 'bucket': 'AVOID_OR_DEEP_VALUE_ONLY'}
```

### Perturbation Challenge

1. Extend `score_company` to accept `mcap`, `debt`, `cash`, and `ebitda`, compute `EV/EBITDA` and `FCF Yield`, and rank a 5-stock watchlist by a composite QVM rank.
2. Inspect `tantra-examples/examples/screening/11_qvm_buckets.py` and compare its Quality metrics against our `ROIC - WACC` + Sloan Accruals filter.

### Hand-in Checklist

- [ ] Verified 3-Step and 5-Step DuPont identities match direct `PAT / Equity` to `0.01%`.
- [ ] Confirmed `ROIC < WACC` generates negative EVA even with positive accounting profit.
- [ ] Implemented the Sloan Accruals screen using exact `Decimal` arithmetic.

---

## Practice Problems

1. **Cash Conversion Cycle:** A retailer has DSO = 5 days, DIO = 42 days, and DPO = 60 days. Compute its CCC and explain what the sign means economically.
2. **3-Step DuPont:** A company has Net Margin = `10%`, Asset Turnover = `1.5x`, and Equity Multiplier = `2.0x`. What is its ROE and ROA?
3. **5-Step DuPont:** A firm has Tax Burden = `0.75`, Interest Burden = `0.80`, Operating Margin = `15%`, Asset Turnover = `1.2x`, and Equity Multiplier = `2.5x`. Compute its ROE.
4. **EVA Calculation:** A business earns EBIT of ₹200 Cr (tax rate 25%) on Invested Capital of ₹1,000 Cr. Its WACC is `11%`. Compute NOPAT, ROIC, and EVA in ₹ Cr.
5. **EV/EBITDA Consistency:** Stock trades at ₹300 with 20 Cr shares. Debt is ₹1,500 Cr, Cash is ₹500 Cr, and EBITDA is ₹700 Cr. Compute Market Cap, EV, and EV/EBITDA.
6. **Sloan Accruals:** A firm reports PAT = ₹90 Cr, CFO = ₹30 Cr, and Average Total Assets = ₹600 Cr. Compute the Sloan Accruals Ratio and interpret the signal.

### Solutions

1. `CCC = 5 + 42 - 60 = -13 days`. Negative CCC means the retailer collects cash from customers 13 days *before* it has to pay suppliers — suppliers finance its working capital!
2. `ROA = 10% * 1.5 = 15.00%`; `ROE = 15.00% * 2.0 = 30.00%`.
3. `ROE = 0.75 * 0.80 * 0.15 * 1.2 * 2.5 = 0.27` = **`27.00%`**.
4. `NOPAT = 200 * 0.75 = ₹150 Cr`; `ROIC = 150 / 1000 = 15.00%`; `EVA = (0.15 - 0.11) * 1000 = +₹40.00 Cr`.
5. `Market Cap = 300 * 20 = ₹6,000 Cr`; `EV = 6,000 + 1,500 - 500 = ₹7,000 Cr`; `EV/EBITDA = 7,000 / 700 = 10.00x`.
6. `Accruals = 90 - 30 = ₹60 Cr`; `Sloan Ratio = 60 / 600 = +10.00%` (high-accrual red flag; earnings likely to mean-revert downward).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. Which ratio removes Inventory from Current Assets? | Current Ratio | Quick Ratio | Asset Turnover | Interest Coverage | **B** |
| 2. In 5-Step DuPont, `EBT / EBIT` measures: | Tax Burden | Interest Burden | Operating Margin | Asset Turnover | **B** |
| 3. Growth destroys shareholder value whenever: | `ROE > 15%` | `ROIC < WACC` | `D/E < 0.5x` | `CCC < 0` | **B** |
| 4. Which numerator correctly pairs with EBITDA? | Share Price | Market Cap | Enterprise Value (EV) | Book Value | **C** |
| 5. A cyclical steel stock trading at `P/E = 4x` is most likely near: | Cycle trough | Cycle earnings peak | Bankruptcy | Fair value | **B** |
| 6. A negative Sloan Accruals Ratio (`CFO > PAT`) indicates: | Accounting fraud | Conservative, cash-backed earnings | Negative EBITDA | Insolvent balance sheet | **B** |
| 7. Which metric best detects debt-juiced ROE? | Gross Margin | Equity Multiplier (`Assets / Equity`) | DSO | Dividend Yield | **B** |

---

## Glossary

- **Cash Conversion Cycle (CCC):** `DSO + DIO - DPO` — days cash remains locked in working capital.
- **DuPont Decomposition:** Algebraic breakdown of ROE into profitability, asset efficiency, financial leverage, tax burden, and interest burden.
- **Economic Value Added (EVA):** Economic profit above the cost of all capital: `(ROIC - WACC) * Invested Capital`.
- **Interest Coverage Ratio (ICR):** `EBIT / Interest Expense` — margin of safety for meeting debt service.
- **NOPAT:** Net Operating Profit After Tax (`EBIT * (1 - t)`), measuring unlevered operating earnings available to all capital providers.
- **PEG Ratio:** `P/E` divided by expected EPS growth rate (in %); crude adjustment of P/E for growth.
- **ROIC:** Return on Invested Capital (`NOPAT / Invested Capital`), capital-structure-neutral measure of business quality.
- **Sloan Accruals Ratio:** `(Net Income - CFO) / Average Total Assets`, quantifying the non-cash portion of earnings.

---

**Next:** [3.3 — Time Value of Money, NPV/IRR, Cost of Capital (WACC) & CAPM](03-tvm-wacc-capm.md)
