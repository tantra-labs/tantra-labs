# 3.4 — Valuation Methods (DDM, DCF, EV/EBITDA, SOTP) & 3-Statement Modeling

> **Part III: Fundamental Analysis, Valuation & Financial Modeling** | **Focus:** DDM, FCFF/FCFE DCF, Sensitivity Grids, Relative/SOTP Valuation & 3-Statement Modeling  
> **Program Learning Outcome (PLO):** Value businesses from first principles using Multi-Stage DDM, FCFF/FCFE DCF with EV-to-Equity bridges and sensitivity matrices, Sum-of-the-Parts (SOTP) conglomerate models, and a fully balanced, circularity-free 3-statement financial model.  
> **Prerequisites:** [3.3 — Time Value of Money, NPV/IRR, Cost of Capital (WACC) & CAPM](03-tvm-wacc-capm.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Build **Single-Stage (Gordon Growth)** and **Multi-Stage Dividend Discount Models (DDM)** for mature cash-returning franchises.
2. Construct a full **Enterprise DCF (FCFF discounted at WACC)** and **Equity DCF (FCFE discounted at Ke)**, bridge **Enterprise Value to Equity Value**, and stress-test **Terminal Value** across `WACC × g` sensitivity tables.
3. Apply **Relative / Comps Valuation** (`P/E`, `EV/EBITDA`, `EV/Sales`, justified `P/B` from ROE) and **Sum-of-the-Parts (SOTP)** valuation for multi-business Indian conglomerates (such as Reliance Industries or ITC).
4. Architect a dynamic **3-Statement Financial Model** wired through supporting schedules (Revenue Builder, Asset/Depreciation, Working Capital, and Debt/Interest) that balances `Assets == Liabilities + Equity` to the exact paisa without circularity bugs.

---

## 1. Dividend Discount Model (DDM): Pricing Cash Paid to Owners

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine buying an apple orchard strictly for the baskets of apples it drops into your hands every autumn (**dividends**). How much is the orchard worth today? Simply the present value of every basket of apples it will ever give you, discounted at your required equity return (`Ke`).

- If the orchard is mature and grows steadily at `g` forever, use the **Gordon Growth Model**.
- If it is a young orchard growing fast for 3–5 years before slowing to mature speed, value the **fast-growth years individually** and then attach a Gordon Growth **Terminal Value** for the steady years after!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Single-Stage Gordon Growth DDM (requires Ke > g):
    D1 = D0 * (1 + g)
    P0 = D1 / (Ke - g)

Two-Stage DDM (High growth g1 for N years, then perpetual g2):
    P0 = Sum_{t=1..N} [ D_t / (1 + Ke)^t ]  +  [ TV_N / (1 + Ke)^N ]
    where TV_N = D_{N+1} / (Ke - g2)
```

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# 1. Single-stage Gordon Growth: D0 = ₹20, g = 6%, Ke = 11%
d0_single = Decimal("20.00")
g_single = Decimal("0.06")
ke_single = Decimal("0.11")
d1_single = d0_single * (Decimal("1") + g_single)
p0_single = d1_single / (ke_single - g_single)

# 2. Two-stage DDM: D0 = ₹10, g1 = 15% for 3 yrs, then g2 = 6% forever, Ke = 12%
d = Decimal("10.00")
g1, g2, ke = Decimal("0.15"), Decimal("0.06"), Decimal("0.12")

pv_explicit = Decimal("0")
for t in range(1, 4):
    d = d * (Decimal("1") + g1)
    pv_explicit += d / ((Decimal("1") + ke) ** t)

d4 = d * (Decimal("1") + g2)
tv3 = d4 / (ke - g2)
pv_tv3 = tv3 / ((Decimal("1") + ke) ** 3)
p0_two_stage = pv_explicit + pv_tv3
tv_share_pct = (pv_tv3 / p0_two_stage) * Decimal("100")

print(f"Gordon Single-Stage Value: ₹{q2(p0_single)}")
print(f"Two-Stage Explicit PV:     ₹{q2(pv_explicit)} | PV(TV3): ₹{q2(pv_tv3)} ({q2(tv_share_pct)}% of total)")
print(f"Two-Stage Intrinsic Value: ₹{q2(p0_two_stage)}")
```

Output:

```text
Gordon Single-Stage Value: ₹424.00
Two-Stage Explicit PV:     ₹31.64 | PV(TV3): ₹191.25 (85.81% of total)
Two-Stage Intrinsic Value: ₹222.88
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Zero-dividend compounders:** DDM is useless for high-ROIC firms that retain 100% of earnings to reinvest (or return cash via buybacks). For those, step up to **Free Cash Flow DCF**.
- **Unsustainable payout ratio:** Check `Sustainable Growth g = ROE * (1 - Payout Ratio)`. A company paying out 90% of earnings cannot claim a 15% perpetual dividend growth rate unless ROE is an impossible 150%!

---

## 2. Discounted Cash Flow (DCF): FCFF vs. FCFE, EV Bridge & Terminal Value

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Buying a company is like buying a rental house that comes with a mortgage and a pile of cash locked in the basement safe. There are two clean ways to value your equity stake:

1. **Enterprise Approach (FCFF → WACC → EV → Equity):** Value the *entire house* from its pre-mortgage rent (**FCFF**, discounted at **WACC**) to get **Enterprise Value (EV)**. Then subtract the mortgage (**Debt**), subtract any co-owner's slice (**Minority Interest & Preferred Stock**), and add back the cash sitting in the safe (**Cash**) to get **Equity Value**.
2. **Direct Equity Approach (FCFE → Ke → Equity):** Subtract mortgage payments first to find cash left strictly for the homeowner (**FCFE**), and discount directly at the homeowner's required return (**Ke**).

**Never mix the two:** discounting FCFF at Ke or FCFE at WACC is the #1 valuation blunder in finance!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Cash Flow Formulas:
    FCFF = EBIT * (1 - t) + D&A - Capex - ΔOperating_WC
    FCFE = PAT + D&A - Capex - ΔOperating_WC + (New Debt Issued - Debt Repaid)

Enterprise Value to Equity Value Bridge:
    EV           = Market Cap + Total Debt + Preferred Stock + Minority Interest - Cash
    Equity Value = EV - Total Debt - Preferred Stock - Minority Interest + Cash

Terminal Value (Two Methods — Always Cross-Check Both!):
    1. Perpetuity Growth:  TV_N = FCFF_{N+1} / (WACC - g)
    2. Exit Multiple:      TV_N = EBITDA_N * Peer_Exit_EV_EBITDA
```

Let us value **Narmada Industrials Ltd.** (₹ Cr) with a 5-year FCFF forecast, bridge to per-share intrinsic value, cross-check Terminal Value via Exit Multiple, and build a **`WACC × g` sensitivity table**:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

fcffs = [Decimal("120"), Decimal("138"), Decimal("158"), Decimal("180"), Decimal("200")]
debt = Decimal("450")
minority_interest = Decimal("50")
cash = Decimal("250")
shares = Decimal("10")          # Crore
yr5_ebitda = Decimal("350")
exit_mult = Decimal("10.0")

def dcf_per_share(wacc: Decimal, g: Decimal) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    pv_explicit = sum(
        cf / ((Decimal("1") + wacc) ** (t + 1)) for t, cf in enumerate(fcffs)
    )
    tv5 = (fcffs[-1] * (Decimal("1") + g)) / (wacc - g)
    pv_tv5 = tv5 / ((Decimal("1") + wacc) ** len(fcffs))
    ev = pv_explicit + pv_tv5
    eq_val = ev - debt - minority_interest + cash
    per_share = eq_val / shares
    tv_pct = (pv_tv5 / ev) * Decimal("100")
    return ev, eq_val, per_share, tv_pct

ev, eq_val, fair_px, tv_pct = dcf_per_share(Decimal("0.11"), Decimal("0.05"))
tv_exit = yr5_ebitda * exit_mult
print(f"EV: ₹{q2(ev)} Cr | Equity Value: ₹{q2(eq_val)} Cr | Fair Value: ₹{q2(fair_px)}/sh")
print(f"TV Share of EV: {q2(tv_pct)}% | Exit-Multiple TV Check (10x Yr5 EBITDA): ₹{q2(tv_exit)} Cr")

print("\nSensitivity Grid: Intrinsic Value per Share (₹) across WACC x Terminal g")
g_vals = [Decimal("0.04"), Decimal("0.05"), Decimal("0.06")]
w_vals = [Decimal("0.10"), Decimal("0.11"), Decimal("0.12")]
print("WACC \\ g  |   4.0%   |   5.0%   |   6.0%")
for w in w_vals:
    row = [f"₹{q2(dcf_per_share(w, g)[2]):>7}" for g in g_vals]
    print(f"  {q2(w * Decimal('100'))}%  | " + " | ".join(row))
```

Output:

```text
EV: ₹2649.98 Cr | Equity Value: ₹2399.98 Cr | Fair Value: ₹240.00/sh
TV Share of EV: 78.38% | Exit-Multiple TV Check (10x Yr5 EBITDA): ₹3500.00 Cr

Sensitivity Grid: Intrinsic Value per Share (₹) across WACC x Terminal g
WACC \ g  |   4.0%   |   5.0%   |   6.0%
  10.00%  | ₹ 249.15 | ₹ 294.68 | ₹ 362.99
  11.00%  | ₹ 208.63 | ₹ 240.00 | ₹ 283.91
  12.00%  | ₹ 178.28 | ₹ 200.98 | ₹ 231.24
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **The Terminal Value Tail Wags the Dog:** Notice `78.38%` of Narmada's entire Enterprise Value lives inside Terminal Value — and a tiny `1%` tweak to WACC or `g` swings fair value from **₹178.28 to ₹362.99**! Never present a DCF as a single "magic number"; always present a **valuation range** and demand a **Margin of Safety** (e.g., buy only 25–30% below base value).
- **Perpetual `g` cap:** Terminal `g` should never exceed long-run nominal GDP growth (typically `4%–6%` in India, `2%–3%` in the US). Assuming `9%` perpetual growth implies the company eventually becomes larger than Planet Earth.

---

## 3. Relative Valuation, Comps & Sum-of-the-Parts (SOTP)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine valuing an Indian conglomerate like **Reliance Industries** or **ITC**, which owns a fast-growing consumer FMCG business, a telecom/digital network, and a cyclical energy/commodity business all under one stock ticker. Slapping a single blended `P/E` on the whole company makes no sense — FMCG deserves `22x` EV/EBITDA while refining deserves `6.5x`. **Sum-of-the-Parts (SOTP)** dissects the conglomerate into standalone divisions, values each division against its true pure-play peers, subtracts corporate overhead and net debt, and applies a **holding-company (conglomerate) discount** (typically `10%–20%`) for capital-allocation friction.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Justified P/B from Fundamentals (Gordon Link):
    Justified P/B = (ROE - g) / (Ke - g)
    (If ROE == Ke, fair P/B is exactly 1.0x! Premium P/B requires ROE > Ke.)

SOTP Valuation:
    Net SOTP Equity = Sum(Segment_i Value) - Unallocated Corporate Cost - Net Debt
    Fair SOTP Value = Net SOTP Equity * (1 - Conglomerate_Discount)
```

Let us value **Bharat Diversified Conglomerate Ltd.** (₹ Cr):

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

segments = [
    ("Consumer FMCG",    Decimal("2400"), Decimal("22.0")),
    ("Telecom & Digital", Decimal("3000"), Decimal("11.0")),
    ("Energy & Materials", Decimal("4000"), Decimal("6.5")),
]

gross_ev = Decimal("0")
for name, ebitda, mult in segments:
    seg_ev = ebitda * mult
    gross_ev += seg_ev
    print(f"  {name:<20} | EBITDA ₹{ebitda} Cr x {mult}x = ₹{q2(seg_ev)} Cr")

corp_overhead_val = Decimal("300") * Decimal("10.0")  # Unallocated HQ cost
net_debt = Decimal("12000")
holdco_discount = Decimal("0.10")
shares = Decimal("100")  # Crore

undiscounted_eq = gross_ev - corp_overhead_val - net_debt
fair_sotp_eq = undiscounted_eq * (Decimal("1") - holdco_discount)
fair_per_share = fair_sotp_eq / shares
market_price = Decimal("700.00")
margin_of_safety = ((fair_per_share - market_price) / fair_per_share) * Decimal("100")

# Justified P/B sanity check: ROE 18%, Ke 12%, g 6%
justified_pb = (Decimal("0.18") - Decimal("0.06")) / (Decimal("0.12") - Decimal("0.06"))

print(f"Gross Segment EV:   ₹{q2(gross_ev)} Cr | Undiscounted Equity: ₹{q2(undiscounted_eq)} Cr")
print(f"Fair SOTP Value (10% Holdco Disc): ₹{q2(fair_sotp_eq)} Cr -> ₹{q2(fair_per_share)}/share")
print(f"At ₹{market_price}/share -> Margin of Safety: {q2(margin_of_safety)}% (UNDERVALUED)")
print(f"Justified P/B (ROE 18%, Ke 12%, g 6%): {q2(justified_pb)}x")
```

Output:

```text
  Consumer FMCG        | EBITDA ₹2400 Cr x 22.0x = ₹52800.00 Cr
  Telecom & Digital    | EBITDA ₹3000 Cr x 11.0x = ₹33000.00 Cr
  Energy & Materials   | EBITDA ₹4000 Cr x 6.5x = ₹26000.00 Cr
Gross Segment EV:   ₹111800.00 Cr | Undiscounted Equity: ₹96800.00 Cr
Fair SOTP Value (10% Holdco Disc): ₹87120.00 Cr -> ₹871.20/share
At ₹700.00/share -> Margin of Safety: 19.65% (UNDERVALUED)
Justified P/B (ROE 18%, Ke 12%, g 6%): 2.00x
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **The "Peer Bubble" Trap:** Relative valuation only tells you whether Stock A is cheaper than Stock B. In 2000 (dot-com) or 2021 (unprofitable SaaS), trading at `25x EV/Sales` when peers traded at `40x EV/Sales` looked "cheap" on comps while both crashed 80%! Always anchor relative multiples back to an intrinsic DCF.
- **Value Traps in SOTP:** A conglomerate can trade at a 40% SOTP discount for a *decade* if management refuses to demerge units or wastes cash flow from its crown jewel subsidizing a dying division. Always look for a **catalyst** (demerger, listing of subsidiary, buyback).

---

## 4. 3-Statement Financial Modeling Architecture

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A professional financial model is NOT three disconnected spreadsheets — it is a **Swiss watch** built from four gearboxes (**Supporting Schedules**) that drive the three statements automatically:

1. **Revenue Builder:** `Volume × Average Selling Price (ASP)` (never just "grow revenue 12% blindly").
2. **Asset & Depreciation Schedule:** `Ending PPE = Beginning PPE + Capex - Depreciation`.
3. **Working Capital Schedule:** `Receivables`, `Inventory`, and `Payables` driven by DSO/DIO/DPO (or % of Sales/COGS) → feeds `ΔWC` into CFO.
4. **Debt & Interest Schedule:** `Ending Debt = Beginning Debt + Borrowing - Repayment` → feeds `Interest` into P&L and cash flows into CFF.

**Avoiding Circularity:** If Interest Expense uses *Average* Debt (`(Beg + End)/2`), Ending Debt depends on Cash, which depends on PAT, which depends on Interest — an infinite loop! Institutional models eliminate circularity cleanly by computing interest on **Beginning Debt** (or gating average-debt iteration behind an explicit convergence switch).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Let us wire a complete Year-0 → Year-1 **3-Statement Model** in exact `Decimal` Python and prove `Assets - (Liabilities + Equity) == Decimal("0.00")`:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# --- Year 0 Starting Balance Sheet (₹ Cr) ---
y0_cash = Decimal("100.00")
y0_rec = Decimal("80.00")
y0_inv = Decimal("60.00")
y0_ppe = Decimal("400.00")
y0_pay = Decimal("50.00")
y0_debt = Decimal("200.00")
y0_sc = Decimal("100.00")
y0_re = Decimal("290.00")
assert (y0_cash + y0_rec + y0_inv + y0_ppe) == (y0_pay + y0_debt + y0_sc + y0_re)

# --- Schedule 1: Revenue Builder (Volume x Price) ---
units_cr = Decimal("10.00")
asp_inr = Decimal("55.00")
y1_rev = units_cr * asp_inr                        # ₹550.00 Cr
y1_cogs = y1_rev * Decimal("0.60")                 # ₹330.00 Cr
y1_opex = Decimal("100.00")
y1_ebitda = y1_rev - y1_cogs - y1_opex             # ₹120.00 Cr

# --- Schedule 2: Asset, Capex & Depreciation ---
y1_capex = Decimal("70.00")
y1_dep = y0_ppe * Decimal("0.10")                  # ₹40.00 Cr
y1_ppe = y0_ppe + y1_capex - y1_dep                # ₹430.00 Cr

# --- Schedule 3: Working Capital ---
y1_rec = y1_rev * Decimal("0.16")                  # ₹88.00 Cr
y1_inv = y1_cogs * Decimal("0.20")                 # ₹66.00 Cr
y1_pay = y1_cogs * Decimal("0.18")                 # ₹59.40 Cr
delta_wc_cash = -(y1_rec - y0_rec) - (y1_inv - y0_inv) + (y1_pay - y0_pay)  # -₹4.60 Cr

# --- Schedule 4: Debt & Interest (Beginning-Debt Basis -> ZERO Circularity!) ---
y1_debt_repay = Decimal("20.00")
y1_interest = y0_debt * Decimal("0.08")            # ₹16.00 Cr
y1_debt = y0_debt - y1_debt_repay                  # ₹180.00 Cr

# --- Statement 1: Income Statement ---
y1_ebit = y1_ebitda - y1_dep                       # ₹80.00 Cr
y1_pbt = y1_ebit - y1_interest                     # ₹64.00 Cr
y1_tax = y1_pbt * Decimal("0.25")                  # ₹16.00 Cr
y1_pat = y1_pbt - y1_tax                           # ₹48.00 Cr
y1_div = y1_pat * Decimal("0.25")                  # ₹12.00 Cr

# --- Statement 2: Cash-Flow Statement ---
y1_cfo = y1_pat + y1_dep + delta_wc_cash           # ₹83.40 Cr
y1_cfi = -y1_capex                                 # -₹70.00 Cr
y1_cff = -y1_debt_repay - y1_div                   # -₹32.00 Cr
y1_cash = y0_cash + y1_cfo + y1_cfi + y1_cff       # ₹81.40 Cr

# --- Statement 3: Balance Sheet & Exact Balance Check ---
y1_re = y0_re + y1_pat - y1_div                    # ₹326.00 Cr
y1_assets = y1_cash + y1_rec + y1_inv + y1_ppe     # ₹665.40 Cr
y1_liab = y1_pay + y1_debt                         # ₹239.40 Cr
y1_equity = y0_sc + y1_re                          # ₹426.00 Cr
balance_diff = y1_assets - (y1_liab + y1_equity)

assert balance_diff == Decimal("0.00")
print(f"Y1 P&L  | Rev: ₹{q2(y1_rev)} | EBITDA: ₹{q2(y1_ebitda)} | EBIT: ₹{q2(y1_ebit)} | PAT: ₹{q2(y1_pat)} Cr")
print(f"Y1 Cash | CFO: ₹{q2(y1_cfo)} | CFI: ₹{q2(y1_cfi)} | CFF: ₹{q2(y1_cff)} | End Cash: ₹{q2(y1_cash)} Cr")
print(f"Y1 BS   | Assets: ₹{q2(y1_assets)} == Liab (₹{q2(y1_liab)}) + Equity (₹{q2(y1_equity)}) | Diff: {q2(balance_diff)}")
```

Output:

```text
Y1 P&L  | Rev: ₹550.00 | EBITDA: ₹120.00 | EBIT: ₹80.00 | PAT: ₹48.00 Cr
Y1 Cash | CFO: ₹83.40 | CFI: ₹-70.00 | CFF: ₹-32.00 | End Cash: ₹81.40 Cr
Y1 BS   | Assets: ₹665.40 == Liab (₹239.40) + Equity (₹426.00) | Diff: 0.00
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Hardcoding a "Plug" to force balance:** If your Balance Sheet is off by ₹4.60 Cr, *never* plug the difference into "Other Liabilities" to hide it! A non-zero balance check is a gift — it proves a cash-flow sign flip (usually forgetting that an Asset increase is a cash *outflow*).
- **Zero-Capex perpetual growth:** Never model revenue growing 15%/year while Capex drops below Depreciation! To grow physical capacity, Capex must exceed Depreciation (`Capex > D&A`) and working capital must scale with revenue.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and teach these four concepts aloud:

1. **Why must FCFF be discounted at WACC and bridged to Equity Value, whereas FCFE is discounted directly at `Ke`?**
2. **If Terminal Value makes up 75% of your DCF, how do you prevent "garbage-in, garbage-out" false precision?**
3. **Why does a justified `P/B` exceed `1.0x` ONLY when `ROE > Ke`?**
4. **Trace how a circular reference happens in a 3-statement model's Interest line, and how the Beginning-Debt convention eliminates it.**

### Causal Blueprint: 3-Statement Model to Valuation

```text
[1. Revenue Builder]  [2. PPE & Dep]  [3. Working Capital]  [4. Debt & Interest]
         |                  |                   |                     |
         +------------------+-------------------+---------------------+
                            v
               +-------------------------+
               |   Income Statement      | ---> PAT & EBIT*(1-t)
               +------------+------------+
                            |
                            v
               +-------------------------+
               |   Cash-Flow Statement   | ---> CFO, Capex -> FCFF / FCFE
               +------------+------------+            |
                            |                         v
                            v                +------------------+
               +-------------------------+   | DCF / SOTP Engine|
               |   Balance Sheet         |   | Intrinsic Value  |
               | Check: A - L - E == 0   |   +------------------+
               +-------------------------+
```

---

## Tantra Verification Lab

### Lab Goal

Extend our 1-year **3-Statement Model** into a **3-Year Rolling Projection Engine**, extract annual **FCFF** directly from the balanced model, discount it into an intrinsic share price, and cross-check it against Tantra's fundamental value screeners (`tantra-examples/examples/screening/01_multibagger_screener.py`, `04_intelligent_investor_screener.py`, `05_net_net_screener.py`).

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.screener import load_catalog

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def run_3stmt_dcf(
    vol_growth: Decimal,
    wacc: Decimal,
    term_g: Decimal,
    shares: Decimal = Decimal("10"),
) -> dict[str, Decimal]:
    cash, rec, inv, ppe = Decimal("100"), Decimal("80"), Decimal("60"), Decimal("400")
    pay, debt, sc, re = Decimal("50"), Decimal("200"), Decimal("100"), Decimal("290")
    units = Decimal("10.00")
    asp = Decimal("55.00")

    fcffs: list[Decimal] = []
    for yr in range(1, 4):
        if yr > 1:
            units = units * (Decimal("1") + vol_growth)
        rev = units * asp
        cogs = rev * Decimal("0.60")
        opex = Decimal("100")
        ebitda = rev - cogs - opex

        capex = Decimal("70")
        dep = ppe * Decimal("0.10")
        new_ppe = ppe + capex - dep

        new_rec = rev * Decimal("0.16")
        new_inv = cogs * Decimal("0.20")
        new_pay = cogs * Decimal("0.18")
        delta_wc_outflow = (new_rec - rec) + (new_inv - inv) - (new_pay - pay)

        interest = debt * Decimal("0.08")
        debt_repay = Decimal("20")
        new_debt = debt - debt_repay

        ebit = ebitda - dep
        pbt = ebit - interest
        tax = pbt * Decimal("0.25")
        pat = pbt - tax
        div = pat * Decimal("0.25")

        cfo = pat + dep - delta_wc_outflow
        new_cash = cash + cfo - capex - debt_repay - div
        new_re = re + pat - div

        assert (new_cash + new_rec + new_inv + new_ppe) - (new_pay + new_debt + sc + new_re) == Decimal("0")

        # Extract exact FCFF = NOPAT + Dep - Capex - ΔWC
        fcff = ebit * Decimal("0.75") + dep - capex - delta_wc_outflow
        fcffs.append(fcff)

        cash, rec, inv, ppe, pay, debt, re = new_cash, new_rec, new_inv, new_ppe, new_pay, new_debt, new_re

    pv_exp = sum(cf / ((Decimal("1") + wacc) ** (i + 1)) for i, cf in enumerate(fcffs))
    tv = (fcffs[-1] * (Decimal("1") + term_g)) / (wacc - term_g)
    pv_tv = tv / ((Decimal("1") + wacc) ** len(fcffs))
    ev = pv_exp + pv_tv
    # Bridge using Year-0 starting Net Debt (200 - 100 = 100)
    eq_val = ev - Decimal("200") + Decimal("100")
    return {"ev": q2(ev), "equity_value": q2(eq_val), "fair_price": q2(eq_val / shares)}

catalog = load_catalog()
print(f"Tantra Screener Catalog Verified: {len(catalog.metrics)} metrics.")
for label, vg in [("Bear (5% vol growth)", Decimal("0.05")),
                  ("Base (10% vol growth)", Decimal("0.10")),
                  ("Bull (15% vol growth)", Decimal("0.15"))]:
    res = run_3stmt_dcf(vg, wacc=Decimal("0.11"), term_g=Decimal("0.05"))
    print(f"{label:<22} -> EV: ₹{res['ev']} Cr | Equity: ₹{res['equity_value']} Cr | Fair Price: ₹{res['fair_price']}/sh")
```

### Expected Output

```text
Tantra Screener Catalog Verified: <N> metrics.
Bear (5% vol growth)   -> EV: ₹637.38 Cr | Equity: ₹537.38 Cr | Fair Price: ₹53.74/sh
Base (10% vol growth)  -> EV: ₹806.59 Cr | Equity: ₹706.59 Cr | Fair Price: ₹70.66/sh
Bull (15% vol growth)  -> EV: ₹980.57 Cr | Equity: ₹880.57 Cr | Fair Price: ₹88.06/sh
```

### Perturbation Challenge

1. Add a **Margin-of-Safety signal** comparing `fair_price` against a live or synthetic market price: output `STRONG_BUY` when `Market Price <= 0.70 * fair_price`, `HOLD` between `0.70` and `1.10`, and `OVERVALUED` above `1.10`.
2. Inspect `tantra-examples/examples/screening/05_net_net_screener.py` to see Ben Graham's extreme liquidation-floor valuation (`NCAV`) compared to going-concern DCF.

### Hand-in Checklist

- [ ] Built exact-`Decimal` DDM, FCFF DCF, and SOTP valuation engines.
- [ ] Generated a `3 × 3` `WACC × g` sensitivity table and cross-checked Terminal Value via Exit Multiple.
- [ ] Verified `Assets - Liabilities - Equity == Decimal("0.00")` across every projected year of the 3-statement model.

---

## Practice Problems

1. **Gordon Growth DDM:** A company just paid `D0 = ₹12.00`. Dividends grow at `5%` forever and `Ke = 11%`. Compute its intrinsic value per share.
2. **FCFF Calculation:** A firm has EBIT = ₹300 Cr, Tax Rate = `25%`, D&A = ₹50 Cr, Capex = ₹80 Cr, and Operating Working Capital increases by ₹25 Cr. Compute FCFF.
3. **EV-to-Equity Bridge:** Your DCF computes Enterprise Value = ₹4,200 Cr. The company has Total Debt = ₹900 Cr, Minority Interest = ₹150 Cr, Cash = ₹450 Cr, and 20 Cr shares. Compute Equity Value and intrinsic price per share.
4. **Justified P/B:** Bank A earns `ROE = 16%` and Bank B earns `ROE = 10%`. Both have `Ke = 12%` and perpetual growth `g = 6%`. Compute each bank's justified P/B multiple.
5. **SOTP Conglomerate:** A conglomerate has Division X (EBITDA ₹500 Cr, peer `12x`), Division Y (EBITDA ₹400 Cr, peer `8x`), Net Debt ₹1,200 Cr, and a 15% holding-company discount. Compute Fair SOTP Equity Value.

### Solutions

1. `D1 = 12 * 1.05 = ₹12.60`; `P0 = 12.60 / (0.11 - 0.05) = 12.60 / 0.06 = ₹210.00`.
2. `NOPAT = 300 * 0.75 = ₹225 Cr`; `FCFF = 225 + 50 - 80 - 25 = ₹170.00 Cr`.
3. `Equity Value = 4200 - 900 - 150 + 450 = ₹3,600.00 Cr`. Intrinsic price = `3600 / 20 = ₹180.00/share`.
4. Bank A: `(16 - 6) / (12 - 6) = 10 / 6 = 1.67x`. Bank B: `(10 - 6) / (12 - 6) = 4 / 6 = 0.67x` (trades below book because `ROE < Ke`!).
5. Gross EV = `500*12 + 400*8 = 6000 + 3200 = ₹9,200 Cr`. Undiscounted Equity = `9200 - 1200 = ₹8,000 Cr`. Fair SOTP = `8000 * 0.85 = ₹6,800.00 Cr`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. Which discount rate MUST be paired with FCFF? | Cost of Equity (`Ke`) | Risk-Free Rate (`Rf`) | WACC | Pre-Tax `Kd` | **C** |
| 2. To bridge from Enterprise Value to Equity Value, you: | Add Debt, subtract Cash | Subtract Debt, add Cash | Add Debt and Cash | Subtract Cash only | **B** |
| 3. Terminal Value typically represents what share of a 5-year DCF? | 5%–10% | 15%–25% | 60%–80% | Always 100% | **C** |
| 4. Which valuation method best handles multi-sector conglomerates? | Single P/E | Gordon DDM | Sum-of-the-Parts (SOTP) | Quick Ratio | **C** |
| 5. When `ROE < Ke`, a company's justified P/B multiple is: | Above `2.0x` | Exactly `1.0x` | Below `1.0x` | Infinite | **C** |
| 6. How do institutional 3-statement models avoid Interest circularity? | Set Interest to zero | Compute Interest on Beginning Debt | Plug Retained Earnings | Omit Debt Schedule | **B** |
| 7. In a 3-statement model, if `Assets - Liab - Equity != 0`, you should: | Add a plug line | Audit WC & Cash-Flow signs | Change WACC | Ignore small errors | **B** |

---

## Glossary

- **Circularity:** A formula dependency loop (e.g., Interest → PAT → Cash → Debt → Interest) avoided via Beginning-Debt interest scheduling.
- **Enterprise Value (EV):** Total value of a firm's core operating business (`Market Cap + Debt + Pref + Minority Interest - Cash`).
- **Exit Multiple Method:** Estimating Terminal Value as `Year-N EBITDA × Peer EV/EBITDA` to sanity-check perpetuity growth assumptions.
- **FCFF / FCFE:** Free Cash Flow to the Firm (pre-debt, discounted at WACC) vs. Free Cash Flow to Equity (post-debt, discounted at `Ke`).
- **Gordon Growth Model:** Single-stage perpetual dividend valuation `P0 = D1 / (Ke - g)`.
- **Holding-Company Discount:** Valuation haircut (`10%–20%`) applied to conglomerates for capital-allocation drag and tax/structural friction.
- **Margin of Safety:** Buying meaningfully below intrinsic value to absorb modeling error and macro shocks.
- **SOTP (Sum-of-the-Parts):** Valuing each division of a multi-segment company separately before summing and deducting net debt.
- **Terminal Value (TV):** Present value at the end of the explicit forecast horizon of all cash flows generated from Year `N+1` into perpetuity.

---

**Next:** [4.1 — Dow Theory, Market Structure, Trends, S/R & Candlesticks](../p4-technical/01-dow-trends-candlesticks.md)
