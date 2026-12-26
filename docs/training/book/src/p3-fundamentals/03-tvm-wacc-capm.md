# 3.3 — Time Value of Money, NPV/IRR, Cost of Capital (WACC) & CAPM

> **Part III: Fundamental Analysis, Valuation & Financial Modeling** | **Focus:** TVM, Capital Budgeting (NPV/IRR), CAPM, WACC & Market Efficiency (EMH)  
> **Program Learning Outcome (PLO):** Discount any finite, annuity, or growing-perpetuity cash-flow stream with exact `Decimal` math, evaluate capital projects via NPV and bisection IRR while avoiding IRR traps, estimate market-weighted WACC using CAPM, and interpret market efficiency and behavioral anomalies.  
> **Prerequisites:** [3.2 — Ratios, Step-Wise DuPont, ROIC & Earnings Quality](02-ratios-dupont-quality.md) and [2.3 — Bonds Deep Dive: Pricing, YTM, Duration, Convexity, Yield Curves & Credit](../p2-macro/03-bonds-yields-duration-convexity.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Master **Time Value of Money (TVM)** — Future Value, Present Value, Annuities, Growing Perpetuities, and Holding Period Return/Yield — unifying bond pricing (Part II) and equity valuation (Part III) into one discounting engine.
2. Evaluate capital allocation decisions using **NPV**, exact `Decimal` bisection **IRR**, Payback, and Discounted Payback, while diagnosing **reinvestment-rate** and **multiple-IRR** traps.
3. Derive a firm's **Cost of Capital**: after-tax Cost of Debt (`Kd * (1 - t)`), Cost of Preference (`Kp`), Cost of Equity (`Ke`) via **CAPM** (`Rf + Beta * ERP`), and market-weighted **WACC**.
4. Estimate equity **Beta** via OLS regression and explain Beta's statistical pitfalls (regime shifts, leverage changes, thin trading).
5. Distinguish **Weak, Semi-Strong, and Strong-Form EMH** and explain why behavioral anomalies create disciplined edges for fundamental and quant analysts.

---

## 1. Time Value of Money: The Universal Pricing Machine

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Would you rather have **₹10,000 today** or **₹10,000 five years from now**? Today — for three reasons: (1) you can invest it today and earn compounding interest, (2) inflation erodes future rupees, and (3) the future carries uncertainty. That single intuition is the **Time Value of Money (TVM)**.

Notice how TVM is the *exact same machine* we built for bonds in Part II! A bond is simply a fixed-coupon annuity plus a lump-sum principal payment discounted at YTM. An equity stock is simply a stream of future cash flows discounted at the required return. Same physics, different cash-flow uncertainty.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Compounding & Discounting:
    FV = PV * (1 + r)^n
    PV = FV / (1 + r)^n

Ordinary Annuity (n equal payments C at end of each period):
    PV_annuity = C * [1 - (1 + r)^(-n)] / r

Growing Perpetuity (C1 one period from now, growing at constant g forever, r > g):
    PV_perp = C1 / (r - g)

Holding Period Return (HPR) & Annualized Holding Period Yield (HPY):
    HPR = (P1 - P0 + D1) / P0
    Annualized HPY = (1 + HPR)^(1 / years) - 1
```

Let us run all four TVM engines in exact `Decimal` Python:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# 1. Future Value: ₹1,00,000 at 12% for 5 years
pv_lump = Decimal("100000")
r_12 = Decimal("0.12")
fv_5 = pv_lump * ((Decimal("1") + r_12) ** 5)

# 2. Ordinary Annuity PV: ₹50,000/yr for 5 years at 10%
c_ann = Decimal("50000")
r_10 = Decimal("0.10")
discount_factor_5 = Decimal("1") / ((Decimal("1") + r_10) ** 5)
pv_ann = c_ann * (Decimal("1") - discount_factor_5) / r_10

# 3. Growing Perpetuity PV: C1 = ₹100, r = 12%, g = 5%
c1 = Decimal("100")
g = Decimal("0.05")
pv_perp = c1 / (r_12 - g)

# 4. HPR & Annualized HPY (Buy ₹200, Dividend ₹10, Sell ₹230 in 1 year; plus 6-mo 10% HPR)
p0, p1, div = Decimal("200"), Decimal("230"), Decimal("10")
hpr_1y = (p1 - p0 + div) / p0
hpr_6m = Decimal("0.10")
hpy_annualized = ((Decimal("1") + hpr_6m) ** 2) - Decimal("1")

print(f"FV (₹1L @ 12%, 5y):         ₹{q2(fv_5)}")
print(f"PV Annuity (₹50k @ 10%, 5y): ₹{q2(pv_ann)}")
print(f"PV Growing Perpetuity:      ₹{q2(pv_perp)}")
print(f"1-Yr HPR: {q2(hpr_1y * Decimal('100'))}% | 6-Mo 10% HPR Annualized HPY: {q2(hpy_annualized * Decimal('100'))}%")
```

Output:

```text
FV (₹1L @ 12%, 5y):         ₹176234.17
PV Annuity (₹50k @ 10%, 5y): ₹189539.34
PV Growing Perpetuity:      ₹1428.57
1-Yr HPR: 20.00% | 6-Mo 10% HPR Annualized HPY: 21.00%
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **The `g >= r` explosion:** In a growing perpetuity `C1 / (r - g)`, if you set perpetual growth `g` greater than or equal to discount rate `r`, the formula returns infinity or a negative number! No single company can grow faster than the economy (or its cost of capital) *forever*.
- **Nominal vs. Real mismatch:** Never discount **inflation-adjusted (real)** cash flows with a **nominal** discount rate, or nominal cash flows with a real discount rate. Match nominal-to-nominal or real-to-real.

---

## 2. Capital Budgeting: NPV, Exact Bisection IRR & The IRR Traps

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose a factory manager asks for **₹100 Cr today** to build a new assembly line that will pay back cash over the next four years. How do you decide *yes* or *no*?

- **NPV (Net Present Value)** converts every future cash flow into *today's rupees* using your hurdle rate (WACC), then subtracts the ₹100 Cr cost. If `NPV > 0`, the project creates immediate wealth today — **accept it**.
- **IRR (Internal Rate of Return)** flips the question: *"What discount rate makes `NPV = 0`?"* Think of it as the project's break-even interest rate. If `IRR > WACC`, it clears the hurdle.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
NPV(r) = Sum_{t=0..N} [ CF_t / (1 + r)^t ]

IRR is the rate r* such that:
    NPV(r*) = 0
```

Because IRR has no closed-form algebraic solution for `N >= 5`, we solve it deterministically using **exact `Decimal` bisection** (monotonically guaranteed for conventional cash flows where only `CF0 < 0`):

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def npv(rate: Decimal, cashflows: list[Decimal]) -> Decimal:
    total = Decimal("0")
    one_plus_r = Decimal("1") + rate
    for t, cf in enumerate(cashflows):
        total += cf / (one_plus_r ** t)
    return total

def irr_bisection(
    cashflows: list[Decimal],
    low: Decimal = Decimal("-0.50"),
    high: Decimal = Decimal("5.00"),
    tol: Decimal = Decimal("0.00000001"),
) -> Decimal:
    for _ in range(200):
        mid = (low + high) / Decimal("2")
        val = npv(mid, cashflows)
        if abs(val) < tol or (high - low) < tol:
            return mid
        if val > Decimal("0"):
            low = mid
        else:
            high = mid
    return (low + high) / Decimal("2")

# Conventional project (₹ Cr): -100 today, then +35, +40, +45, +30
cfs = [Decimal("-100"), Decimal("35"), Decimal("40"), Decimal("45"), Decimal("30")]
hurdle = Decimal("0.12")

project_npv = npv(hurdle, cfs)
project_irr = irr_bisection(cfs)

# Payback & Discounted Payback
cum, disc_cum = Decimal("0"), Decimal("0")
pb_yr, dpb_yr = Decimal("0"), Decimal("0")
for t in range(1, len(cfs)):
    prev_cum = cum
    cum += cfs[t]
    if pb_yr == Decimal("0") and cum >= Decimal("100"):
        pb_yr = Decimal(t - 1) + (Decimal("100") - prev_cum) / cfs[t]
    pv_cf = cfs[t] / ((Decimal("1") + hurdle) ** t)
    prev_disc = disc_cum
    disc_cum += pv_cf
    if dpb_yr == Decimal("0") and disc_cum >= Decimal("100"):
        dpb_yr = Decimal(t - 1) + (Decimal("100") - prev_disc) / pv_cf

print(f"NPV @ 12%:           ₹{q2(project_npv)} Cr (Accept > 0)")
print(f"Exact Bisection IRR: {q2(project_irr * Decimal('100'))}%")
print(f"Undiscounted Payback: {q2(pb_yr)} yrs | Discounted Payback: {q2(dpb_yr)} yrs")
```

Output:

```text
NPV @ 12%:           ₹14.23 Cr (Accept > 0)
Exact Bisection IRR: 18.64%
Undiscounted Payback: 2.56 yrs | Discounted Payback: 3.25 yrs
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Trap 1 — Multiple Sign Changes (Multiple IRRs):** Consider a mining project with cleanup costs at the end: `CF0 = -100`, `CF1 = +230`, `CF2 = -132`. Plugging into `NPV(r) = 0` gives `100(1+r)^2 - 230(1+r) + 132 = 0`, which factors cleanly into `(10(1+r) - 11)(10(1+r) - 12) = 0` — yielding **TWO valid IRRs: `10.00%` AND `20.00%`**! By Descartes' Rule of Signs, every extra sign flip can spawn another IRR. **NPV never breaks.**
- **Trap 2 — Reinvestment Rate Fantasy:** IRR implicitly assumes every intermediate cash flow is reinvested at the project's own IRR (e.g., `45%`!). NPV assumes reinvestment at the realistic **cost of capital (WACC)**.
- **Trap 3 — Mutually Exclusive Scale Bias:** Would you rather earn `50%` IRR on a ₹1 Lakh project (`NPV = ₹30,000`) or `20%` IRR on a ₹100 Cr project (`NPV = ₹25 Cr`)? Always maximize **NPV**, never IRR.

---

## 3. Cost of Capital: CAPM (`Ke`), `Kd`, `Kp` & Market-Weighted WACC

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Every company funds its assets from up to three investors: **Banks/Bondholders** (debt), **Preference Shareholders**, and **Equity Shareholders**. Each demands a fair rent for their money based on how much risk they bear. **WACC (Weighted Average Cost of Capital)** is simply the blended average rent of the entire funding mix — the exact hurdle rate any new project must beat.

Why is Debt cheaper than Equity? Two reasons: (1) lenders get paid *first* if things go wrong, and (2) the government lets companies deduct interest from taxable profit (**the interest tax shield**), so a `9%` loan at a `25%` tax rate truly costs only `6.75%`!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Cost of Equity (CAPM):
    Ke = Rf + Beta * ERP
    where:
        Rf   = Risk-Free Rate (e.g., 10-Yr Indian G-Sec yield)
        Beta = Cov(R_stock, R_market) / Var(R_market)
        ERP  = Equity Risk Premium (E[R_market] - Rf)

After-Tax Cost of Debt:
    Kd_after_tax = Kd * (1 - Tax_Rate)

Cost of Preference Shares (dividends are NOT tax-deductible):
    Kp = Preferred_Dividend / Preferred_Market_Price

Weighted Average Cost of Capital (MUST use Market-Value Weights!):
    V = E + D + P
    WACC = (E / V) * Ke + (D / V) * Kd * (1 - t) + (P / V) * Kp
```

Let us compute **Vindhya Mobility Ltd.'s** true market-weighted WACC and expose how **book weights** corrupt the hurdle rate:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

rf = Decimal("0.0700")         # 10-Yr Indian G-Sec = 7.00%
erp = Decimal("0.0600")        # Equity Risk Premium = 6.00%
beta = Decimal("1.15")
ke = rf + beta * erp           # 13.90%

kd_pre = Decimal("0.0900")     # Pre-tax debt cost = 9.00%
tax_rate = Decimal("0.25")
kd_after = kd_pre * (Decimal("1") - tax_rate)  # 6.75%
kp = Decimal("0.1000")         # Preference cost = 10.00%

# Market Value Capital Structure (₹ Cr)
m_equity, m_debt, m_pref = Decimal("7000"), Decimal("2500"), Decimal("500")
m_total = m_equity + m_debt + m_pref
wacc_market = (
    (m_equity / m_total) * ke
    + (m_debt / m_total) * kd_after
    + (m_pref / m_total) * kp
)

# WRONG: Book Value Capital Structure (₹ Cr)
b_equity, b_debt, b_pref = Decimal("2000"), Decimal("2500"), Decimal("500")
b_total = b_equity + b_debt + b_pref
wacc_book = (
    (b_equity / b_total) * ke
    + (b_debt / b_total) * kd_after
    + (b_pref / b_total) * kp
)

pct = Decimal("100")
print(f"Ke (CAPM): {q2(ke * pct)}% | After-Tax Kd: {q2(kd_after * pct)}% | Kp: {q2(kp * pct)}%")
print(f"Market-Weighted WACC (CORRECT): {q2(wacc_market * pct)}%")
print(f"Book-Weighted WACC   (WRONG!):  {q2(wacc_book * pct)}% (Understates hurdle by {q2((wacc_market - wacc_book) * Decimal('10000'))} bps)")
```

Output:

```text
Ke (CAPM): 13.90% | After-Tax Kd: 6.75% | Kp: 10.00%
Market-Weighted WACC (CORRECT): 11.92%
Book-Weighted WACC   (WRONG!):  9.94% (Understates hurdle by 198.25 bps)
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Why Book Weights Are Forbidden:** Book equity records historical share issuance from 20 years ago, not what an investor must pay *today* to own the equity claim. Using book weights artificially inflates debt weight, slashes WACC by nearly `200 bps`, and tricks analysts into overvaluing stocks in DCF models.
- **Beta Pitfalls:** Historical OLS Beta (`Cov / Var`) is backward-looking and noisy. Thinly traded small-caps show artificially low Beta (missing price updates look like "low risk"!). When a firm changes its debt load, unlever and relever peer Beta via Hamada's equation: `Beta_L = Beta_U * [1 + (1 - t) * (D / E)]`.
- **Negative-tax-shield companies:** If a loss-making company pays zero corporate tax, its effective marginal tax shield is `0%`, so `Kd_after_tax = Kd` until profitability returns.

---

## 4. Market Efficiency Hypothesis (EMH) & Behavioral Anomalies

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a ₹500 note lying on the floor of Dalal Street at 10 AM. Will it still be there five minutes later? Almost certainly not — thousands of alert eyes sweep the street every second. **Eugene Fama's Efficient Market Hypothesis (EMH)** says stock prices rapidly absorb information in three escalating tiers:

1. **Weak-Form EMH:** Prices already reflect all past price/volume charts → naive technical patterns alone shouldn't beat the market.
2. **Semi-Strong EMH:** Prices immediately absorb all *public* information (earnings releases, RBI rate hikes, annual reports) → reading yesterday's headline news won't generate free alpha.
3. **Strong-Form EMH:** Prices reflect even *private insider* information → empirically false (which is why insider trading is illegal and profitable!).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

How do quants test Semi-Strong EMH around an earnings announcement? Via an **Event Study** computing **Abnormal Return (AR)** and **Cumulative Abnormal Return (CAR)**:

```text
Expected Return (Market Model):  E[R_i,t] = Alpha_i + Beta_i * R_m,t
Abnormal Return:                 AR_i,t   = R_i,t - E[R_i,t]
Cumulative Abnormal Return:      CAR      = Sum_{t=t1..t2} AR_i,t
```

Under strict Semi-Strong EMH, after an earnings surprise on Day 0, `AR` should jump instantly on Day 0 and average **0.00%** from Day +1 to Day +20. In reality, markets frequently exhibit **Post-Earnings Announcement Drift (PEAD)** — a documented behavioral underreaction:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

beta = Decimal("1.20")
# Day 0 (Announcement) and Days +1..+4 post-announcement returns
events = [
    ("Day 0 (Surprise)", Decimal("0.0620"), Decimal("0.0150")),
    ("Day +1",           Decimal("0.0120"), Decimal("0.0025")),
    ("Day +2",           Decimal("0.0095"), Decimal("0.0010")),
    ("Day +3",           Decimal("0.0080"), Decimal("-0.0015")),
    ("Day +4",           Decimal("0.0075"), Decimal("0.0005")),
]

pct = Decimal("100")
post_car = Decimal("0")
for label, r_stock, r_mkt in events:
    expected = beta * r_mkt
    ar = r_stock - expected
    if label != "Day 0 (Surprise)":
        post_car += ar
    print(f"{label:<18} | Stock: {q2(r_stock*pct)}% | Exp: {q2(expected*pct)}% | AR: {q2(ar*pct)}%")

print(f"Post-Announcement Drift (Days +1..+4 CAR): +{q2(post_car * pct)}% (Violates instant Semi-Strong EMH)")
```

Output:

```text
Day 0 (Surprise)   | Stock: 6.20% | Exp: 1.80% | AR: 4.40%
Day +1             | Stock: 1.20% | Exp: 0.30% | AR: 0.90%
Day +2             | Stock: 0.95% | Exp: 0.12% | AR: 0.83%
Day +3             | Stock: 0.80% | Exp: -0.18% | AR: 0.98%
Day +4             | Stock: 0.75% | Exp: 0.06% | AR: 0.69%
Post-Announcement Drift (Days +1..+4 CAR): +3.40% (Violates instant Semi-Strong EMH)
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **The Grossman-Stiglitz Paradox:** If markets were 100% perfectly efficient, no analyst would ever earn back the cost of research; everyone would stop researching, and prices would immediately become *inefficient*! Therefore, markets exist in an **"efficiently inefficient"** equilibrium — hard enough to beat that lazy tips fail, yet imperfect enough to reward deep fundamental and quantitative work.
- **Behavioral Drivers of Anomalies:** Human brains suffer from **anchoring** (driving PEAD), **loss aversion & disposition effect** (selling winners early and holding losers), and **herding/overreaction** (creating Value and Momentum premia). Remember: *anomalies are small, cyclical, and disappear after costs if executed sloppily.*

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and answer from scratch:

1. **Explain why bond pricing (Part II) and equity valuation (Part III) are mathematically the exact same TVM engine.**
2. **Construct a concrete 3-period cash-flow stream (`CF0, CF1, CF2`) that produces TWO different IRRs, and explain why NPV still gives the unambiguous right answer.**
3. **Why must WACC use market-value weights instead of book-value weights, and why is `Kd` multiplied by `(1 - t)` while `Ke` and `Kp` are not?**
4. **State the Grossman-Stiglitz paradox in two plain-English sentences.**

### Causal Map: From Risk-Free Rate to Capital Allocation

```text
10Y G-Sec (Rf) + Beta * ERP ---> Cost of Equity (Ke) ----+
                                                         |
Pre-Tax Debt (Kd) * (1 - t) ---> After-Tax Kd -----------+---> Market-Weighted WACC
                                                         |             |
Preferred Dividend / Price  ---> Cost of Pref (Kp) ------+             v
                                                          Discount Future Cash Flows
                                                                       |
                                                                       v
                                                          NPV > 0  => Create Value
```

---

## Tantra Verification Lab

### Lab Goal

Estimate a stock's empirical **CAPM Beta** using `tantra.quant` (`returns`, `ols`) on synthetic market and stock bars from `tantra_examples`, feed that Beta into our exact-`Decimal` **WACC** calculator, and test an NPV/IRR capital project against the derived hurdle rate.

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns, ols
from tantra_examples import SampleInstruments, synthetic_bars

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Generate synthetic market & stock price series via Tantra
mkt_bars = synthetic_bars(SampleInstruments.NIFTY50, count=60, seed=42)
stk_bars = synthetic_bars(SampleInstruments.RELIANCE, count=60, seed=99)

mkt_closes = [b.close for b in mkt_bars]
stk_closes = [b.close for b in stk_bars]

r_mkt = returns(mkt_closes)
r_stk = returns(stk_closes)

# OLS regression: R_stock = alpha + beta * R_market
fit = ols(r_mkt, r_stk)
beta_est = Decimal(str(fit.slope))

# Feed estimated Beta into exact-Decimal CAPM & WACC
rf = Decimal("0.0700")
erp = Decimal("0.0600")
ke = rf + beta_est * erp
kd_after = Decimal("0.0900") * (Decimal("1") - Decimal("0.25"))
w_e, w_d = Decimal("0.75"), Decimal("0.25")
wacc = w_e * ke + w_d * kd_after

# Evaluate a 3-year expansion project against WACC
cfs = [Decimal("-100"), Decimal("42"), Decimal("46"), Decimal("48")]
project_npv = sum(
    cf / ((Decimal("1") + wacc) ** t) for t, cf in enumerate(cfs)
)

pct = Decimal("100")
print(f"Estimated OLS Beta: {q2(beta_est)}")
print(f"CAPM Ke:            {q2(ke * pct)}% | Market WACC: {q2(wacc * pct)}%")
print(f"Expansion NPV:      ₹{q2(project_npv)} Cr -> {'ACCEPT' if project_npv > 0 else 'REJECT'}")
```

### Expected Output

```text
Estimated OLS Beta: <beta_est>
CAPM Ke:            <ke_pct>% | Market WACC: <wacc_pct>%
Expansion NPV:      ₹<npv_val> Cr -> ACCEPT
```

*(Note: exact `<beta_est>` reflects the deterministic synthetic bar generator for seeds 42 and 99; verify `project_npv > 0` whenever `wacc < IRR`.)*

### Perturbation Challenge

1. Write a `verify_multiple_irr()` test on `[-100, +230, -132]` proving `npv(Decimal("0.10"), cfs) == Decimal("0")` AND `npv(Decimal("0.20"), cfs) == Decimal("0")`.
2. Shock `Rf` upward by `+150 bps` (an RBI tightening cycle) and measure how many ₹ Cr vanish from `project_npv`.

### Hand-in Checklist

- [ ] Solved IRR via exact `Decimal` bisection without using floats or `scipy`.
- [ ] Computed Market-Weighted WACC and verified why Book-Weighted WACC misprices risk.
- [ ] Connected `tantra.quant.ols` Beta estimation directly into CAPM and project NPV.

---

## Practice Problems

1. **Present Value of a Lump Sum:** You need ₹5,00,000 in 4 years. If you can earn `10%` compounded annually, how much must you invest today?
2. **Growing Perpetuity:** A dividend-paying utility will pay `D1 = ₹18.00` next year, growing forever at `4%`. If your required return is `10%`, what is its fair value today?
3. **NPV Decision:** A project costs ₹50 Cr today and returns ₹25 Cr in Year 1, ₹25 Cr in Year 2, and ₹20 Cr in Year 3. At a `10%` WACC, compute NPV and decide whether to accept.
4. **CAPM & WACC:** `Rf = 6.5%`, `ERP = 5.5%`, `Beta = 1.20`, pre-tax `Kd = 8.0%`, tax rate = `25%`. Market Cap = ₹800 Cr, Debt = ₹200 Cr. Compute `Ke`, after-tax `Kd`, and WACC.
5. **Multiple IRR Verification:** For `CF0 = -100`, `CF1 = +230`, `CF2 = -132`, compute NPV at `r = 10%`, `r = 15%`, and `r = 20%`. At which discount rates should you accept the project?
6. **EMH Classification:** A quant finds a trading strategy that earns consistent alpha solely from 50-day moving-average crossovers after transaction costs. Which form of EMH would this violate?

### Solutions

1. `PV = 500000 / (1.10^4) = 500000 / 1.4641 = ₹3,41,506.73`.
2. `PV = 18.00 / (0.10 - 0.04) = 18.00 / 0.06 = ₹300.00`.
3. `PV = 25/1.10 + 25/1.21 + 20/1.331 = 22.7273 + 20.6612 + 15.0263 = ₹58.41 Cr`. `NPV = -50 + 58.41 = +₹8.41 Cr > 0` → **Accept**.
4. `Ke = 6.5% + 1.20 * 5.5% = 13.10%`. `Kd_after = 8.0% * 0.75 = 6.00%`. Weights: `w_e = 0.80`, `w_d = 0.20`. `WACC = 0.80 * 13.10% + 0.20 * 6.00% = 10.48% + 1.20% = 11.68%`.
5. `NPV(10%) = -100 + 230/1.1 - 132/1.21 = -100 + 209.0909 - 109.0909 = 0.00`. `NPV(15%) = -100 + 230/1.15 - 132/1.3225 = -100 + 200 - 99.811 = +0.19`. `NPV(20%) = -100 + 191.6667 - 91.6667 = 0.00`. Accept only when `10% < WACC < 20%`!
6. **Weak-Form EMH** (and therefore also Semi-Strong and Strong forms, since forms are nested).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. In a growing perpetuity `C1 / (r - g)`, what happens as `g` approaches `r`? | Value approaches zero | Value explodes toward infinity | Value equals `C1` | Value equals `r` | **B** |
| 2. When evaluating mutually exclusive projects of different sizes, always choose higher: | IRR | Payback period | NPV | Accounting profit | **C** |
| 3. Which capital component receives a corporate tax shield? | Common Equity | Preference Shares | Debt Interest | Retained Earnings | **C** |
| 4. WACC capital weights must always be calculated using: | Historical Book Values | Current Market Values | Face Value of Shares | Par Value of Debt | **B** |
| 5. In CAPM, systematic (non-diversifiable) market sensitivity is measured by: | Standard Deviation | Alpha | Beta | Current Ratio | **C** |
| 6. Post-Earnings Announcement Drift (PEAD) challenges which EMH form? | Weak Form only | Semi-Strong Form | Strong Form only | None of the above | **B** |
| 7. Which cash-flow pattern can generate multiple IRRs? | `-, +, +, +` | `-, +, -` | `-, 0, +` | `-, +, +, +` at high WACC | **B** |

---

## Glossary

- **Beta (β):** Slope of a stock's return regressed on market returns (`Cov(Ri, Rm) / Var(Rm)`), measuring systematic risk.
- **CAPM (Capital Asset Pricing Model):** `Ke = Rf + Beta * ERP`, linking required equity return to systematic risk.
- **Equity Risk Premium (ERP):** Extra annual return equity investors demand above the risk-free sovereign rate.
- **EMH (Efficient Market Hypothesis):** Framework categorizing how rapidly prices incorporate past (Weak), public (Semi-Strong), and private (Strong) information.
- **IRR (Internal Rate of Return):** Discount rate at which a project's Net Present Value equals zero.
- **NPV (Net Present Value):** Present value of all expected cash inflows minus outflows discounted at the cost of capital.
- **PEAD (Post-Earnings Announcement Drift):** Tendency for stock prices to continue drifting in the direction of an earnings surprise for weeks after announcement.
- **WACC:** Market-value weighted average of after-tax debt, preference, and equity capital costs.

---

**Next:** [3.4 — Valuation Methods (DDM, DCF, EV/EBITDA, SOTP) & 3-Statement Modeling](04-valuation-modeling.md)
