# 1.1 — Money, Compounding, Logs & Exact Decimal Math

> **Part I — Foundations of Capital Markets & Instruments** | **Focus:** Mathematical Hygiene, Time Value of Money & Exact Decimal Computation | **PLO:** PLO-1 (Market Foundations), PLO-6 (Quant Implementation Discipline) | **Prerequisites:** High-school arithmetic and basic Python.

## Learning Objectives

- Distinguish simple interest from compound interest, compute exact CAGR, and estimate doubling times with the Rule of 72.
- Prove mathematically why arithmetic average returns lie and how volatility drag makes a `-50%` drawdown require a `+100%` recovery.
- Convert fluently between percentages, basis points (bps), simple returns, log returns, and Base-100 normalized indices.
- Explain why IEEE-754 binary floats corrupt financial ledgers and enforce exact string-initialized `Decimal` math across all calculations.
- Compute `PV`, `FV`, `PMT`, `NPV`, and `IRR` from first principles with strict cash-flow sign discipline.

---

## 1. Simple vs. Compound Interest, CAGR & the Rule of 72

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine you plant a mango tree that grows 12 mangoes every year. If you eat all 12 mangoes every year and never plant the seeds, after 10 years you still have 1 tree and 120 eaten mangoes. That is **simple interest**: only your original tree produces fruit.

Now imagine instead that every mango seed you harvest gets planted immediately and grows into a new mango-producing tree. By year 10, your trees are growing trees that grow trees. That is **compound interest**: your interest earns its own interest. Over 1 year, simple and compound interest look identical; over 20 years, compound interest completely dominates.

**CAGR (Compound Annual Growth Rate)** runs that story in reverse: if your orchard started with 100 trees and ended 5 years later with 161.05 trees after messy droughts and bumper monsoons, CAGR asks, *"What single smooth, steady yearly growth rate would have taken me from start to finish in 5 years?"*

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Simple Future Value:      FV_simple   = P * (1 + r * t)
Compound Future Value:    FV_compound = P * (1 + r / m)^(m * t)
CAGR:                     CAGR        = (FV / PV)^(1 / t) - 1
Rule of 72 (approx):      t_double   ~= 72 / (r_percent)
Exact Doubling Time:      t_exact     = ln(2) / ln(1 + r)
```

Let us compare ₹1,00,000 invested at `12%` per year for `10` years under simple vs. annual compounding, compute CAGR for a 5-year journey from ₹1,00,000 to ₹1,61,051, and verify the Rule of 72 using exact `Decimal` math.

```python
from decimal import Decimal, ROUND_HALF_UP

P = Decimal("100000")
r = Decimal("0.12")
t = Decimal("10")

fv_simple = P * (Decimal("1") + r * t)
fv_compound = P * ((Decimal("1") + r) ** int(t))
interest_on_interest = fv_compound - fv_simple

# CAGR: ₹1,00,000 -> ₹1,61,051 over 5 years
pv_cagr = Decimal("100000")
fv_cagr = Decimal("161051")
years = Decimal("5")
cagr = ((fv_cagr / pv_cagr).ln() / years).exp() - Decimal("1")

# Rule of 72 vs Exact doubling time at 12%
approx_double = Decimal("72") / Decimal("12")
exact_double = Decimal("2").ln() / (Decimal("1") + r).ln()

q2 = Decimal("0.01")
print(f"Simple FV:            ₹{fv_simple.quantize(q2, ROUND_HALF_UP):,}")
print(f"Compound FV:          ₹{fv_compound.quantize(q2, ROUND_HALF_UP):,}")
print(f"Interest-on-Interest: ₹{interest_on_interest.quantize(q2, ROUND_HALF_UP):,}")
print(f"5-Year CAGR:          {(cagr * Decimal('100')).quantize(q2)}%")
print(f"Rule of 72 vs Exact:  {approx_double} yrs vs {exact_double.quantize(Decimal('0.001'))} yrs")
```

Running this produces exact results:
- `Simple FV:            ₹220,000.00`
- `Compound FV:          ₹310,584.82`
- `Interest-on-Interest: ₹90,584.82` (over 40% of total gain is purely compounding!)
- `5-Year CAGR:          10.00%`
- `Rule of 72 vs Exact:  6 yrs vs 6.116 yrs`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "A 15% CAGR means I earn 15% every year."** False. CAGR completely erases the path. Two funds can both boast a `15%` 5-year CAGR—one climbing smoothly and the other crashing `-45%` in Year 2 before rebounding. If you panicked and withdrew in Year 2, you never experienced the CAGR.
- **Myth 2: "Rule of 72 works at any rate."** Rule of 72 is a Taylor-series shortcut calibrated around `8%` (`72 / 8 = 9.00` vs. exact `9.006` years). At `50%` annual return, `72 / 50 = 1.44` years, whereas exact `ln(2)/ln(1.5) = 1.71` years—nearly a 16% error.
- **Trap: Nominal vs. Effective Rate.** A lender advertising `12%` compounded monthly actually charges `(1 + 0.12/12)^12 - 1 = 12.6825%` effective annual rate (EAR). Always convert quoted rates to EAR before comparing loans or deposits.

---

## 2. Arithmetic vs. Geometric Mean & Volatility Drag

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you put ₹100 in a jar. On Monday, a generous wizard increases your money by `+50%`, so you have ₹150. On Tuesday, a grumpy wizard shrinks your money by `-50%`, taking half of ₹150—leaving you with ₹75.

Now ask a naïve friend: *"What was my average daily return?"* They compute `(+50% + -50%) / 2 = 0%` and tell you that you broke even. Look inside the jar: you are missing ₹25! Why? Because the `-50%` cut hit a **bigger** base (`₹150`), whereas any future gain starts from a **smaller** base (`₹75`). Volatility silently eats compounding. Quants call this **volatility drag** (or variance drain).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Arithmetic Mean:    r_arith = (r_1 + r_2 + ... + r_n) / n
Geometric Mean:     r_geom  = ((1 + r_1) * (1 + r_2) * ... * (1 + r_n))^(1/n) - 1
Recovery Required:  r_recov = L / (1 - L)        (for a drawdown loss L in (0, 1))
Volatility Drag:    r_geom ~= r_arith - (sigma^2) / 2
```

Notice the recovery asymmetry:
- Lose `10%` (`0.10`) -> need `0.10 / 0.90 = +11.11%` to break even.
- Lose `20%` (`0.20`) -> need `0.20 / 0.80 = +25.00%` to break even.
- Lose `50%` (`0.50`) -> need `0.50 / 0.50 = +100.00%` to break even.
- Lose `80%` (`0.80`) -> need `0.80 / 0.20 = +400.00%` to break even.

```python
from decimal import Decimal

returns_series = [Decimal("0.50"), Decimal("-0.50")]
n = Decimal(len(returns_series))

arith_mean = sum(returns_series, Decimal("0")) / n

wealth = Decimal("1")
for r in returns_series:
    wealth *= Decimal("1") + r

geom_mean = (wealth.ln() / n).exp() - Decimal("1")

print(f"Ending Wealth per ₹1: {wealth:.4f}")
print(f"Arithmetic Mean:      {arith_mean * Decimal('100'):.2f}%")
print(f"Geometric Mean:       {geom_mean * Decimal('100'):.2f}%")

for loss_pct in ["10", "20", "50", "80"]:
    loss = Decimal(loss_pct) / Decimal("100")
    recovery = loss / (Decimal("1") - loss)
    print(f"Drawdown -{loss_pct}% -> Recovery needed: +{recovery * Decimal('100'):.2f}%")
```

Outputs:
- `Ending Wealth per ₹1: 0.7500`
- `Arithmetic Mean:      0.00%`
- `Geometric Mean:       -13.40%`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Leveraged 2x ETFs give 2x the index return over a year."** False. If NIFTY 50 goes `+10%` then `-9.09%`, NIFTY ends flat (`0.00%`). A daily 2x product goes `+20%` then `-18.18%`, ending at `1.20 * 0.8182 = 0.9818` (`-1.82%`). Doubling volatility quadruples `sigma^2 / 2`!
- **Edge Case: `-100%` Absorbent Barrier.** If a single period return is `-1.00`, wealth hits `0`, `ln(0)` is undefined, and no finite positive return can ever recover the account. Risk management exists primarily to keep your portfolio far away from the absorbing zero barrier.

---

## 3. Basis Points, Log Returns & Base-100 Normalization

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Three everyday frustrations occur when comparing financial numbers:
1. **"Percentages of percentages" are ambiguous.** If RBI raises the repo rate from `6.00%` to `6.25%`, saying "rates rose 0.25%" sounds tiny, while saying "rates rose 4.17%" confuses listeners. Markets solve this with **basis points (bps)**: `1% = 100 bps`. Saying "RBI hiked by `25 bps`" has zero ambiguity.
2. **Simple returns do not add across time.** Going `+25%` on Monday (`100 -> 125`) and `-20%` on Tuesday (`125 -> 100`) sums to `+5%`, even though you made `0%`. **Log returns** (`ln(P_t / P_{t-1})`) are like steps on a logarithmic staircase: `+ln(1.25) + ln(0.80) = +0.22314 - 0.22314 = 0.00000` exactly!
3. **Raw share prices cannot be compared visually.** Stock A trading at `₹2,400` and Stock B trading at `₹160` live on wildly different scales. **Index normalization (Base 100)** puts both runners at the exact same starting line (`100.00`) on Day 0 so the chart shows pure relative growth.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Basis Points:         1 bps = 0.01% = 0.0001      (100 bps = 1%)
Simple Return:        r_t   = (P_t - P_{t-1}) / P_{t-1} = (P_t / P_{t-1}) - 1
Log Return:           R_t   = ln(P_t / P_{t-1}) = ln(1 + r_t)
Time Additivity:      R_{0->T} = R_1 + R_2 + ... + R_T = ln(P_T / P_0)
Conversion Back:      r_{0->T} = exp(R_{0->T}) - 1
Base-100 Index:       Idx_t = 100 * (P_t / P_0)
```

```python
from decimal import Decimal

# 1. Basis points cost calculation
trade_value = Decimal("500000")
cost_bps = Decimal("15")  # 15 bps total brokerage + statutory charges
cost_inr = trade_value * (cost_bps / Decimal("10000"))

# 2. Simple vs Log returns across time
prices = [Decimal("100"), Decimal("125"), Decimal("100")]
simple_rets = [(prices[i] / prices[i - 1]) - Decimal("1") for i in range(1, len(prices))]
log_rets = [(prices[i] / prices[i - 1]).ln() for i in range(1, len(prices))]

naive_simple_sum = sum(simple_rets, Decimal("0"))
exact_log_sum = sum(log_rets, Decimal("0"))
recovered_total_ret = exact_log_sum.exp() - Decimal("1")

# 3. Base-100 normalization
stock_a = [Decimal("2400"), Decimal("2760")]
stock_b = [Decimal("160"), Decimal("192")]
idx_a = [Decimal("100") * (p / stock_a[0]) for p in stock_a]
idx_b = [Decimal("100") * (p / stock_b[0]) for p in stock_b]

print(f"15 bps on ₹5,00,000:      ₹{cost_inr:.2f}")
print(f"Naive Simple Sum (WRONG): {naive_simple_sum * Decimal('100'):.2f}%")
print(f"Sum of Log Returns:       {exact_log_sum:.6f} -> Total Simple: {recovered_total_ret * Decimal('100'):.2f}%")
print(f"Stock A Base-100:         {[str(x.quantize(Decimal('0.01'))) for x in idx_a]}")
print(f"Stock B Base-100:         {[str(x.quantize(Decimal('0.01'))) for x in idx_b]}")
```

Outputs:
- `15 bps on ₹5,00,000:      ₹750.00`
- `Naive Simple Sum (WRONG): 5.00%`
- `Sum of Log Returns:       0.000000 -> Total Simple: 0.00%`
- `Stock A Base-100:         ['100.00', '115.00']`
- `Stock B Base-100:         ['100.00', '120.00']`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Critical Trap: Cross-Sectional Portfolio Aggregation!** Log returns add cleanly **across time** for a single asset, but they do **NOT** add across assets in a portfolio! If a 50/50 portfolio holds Asset A (`r = +50%`) and Asset B (`r = -50%`), the portfolio simple return is `0.5*(+0.50) + 0.5*(-0.50) = 0%`. The weighted average of their log returns is `0.5*ln(1.5) + 0.5*ln(0.5) = -0.1438` (`-13.4%`)—completely wrong! **Rule:** Use **simple returns** to aggregate across assets; use **log returns** to aggregate across time.
- **Approximation Drift:** For tiny daily returns (`|r| < 1%`), `r ~= R`. For large moves (earnings shocks, crypto, options), `r` and `R` diverge sharply (`+100%` simple = `+69.31%` log). Never mix them in the same table.

---

## 4. Exact `Decimal` Math & Financial Calculator Discipline (`PV`, `FV`, `PMT`, `NPV`, `IRR`)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Why do computers fail basic grocery-store math? Because humans count in Base 10 (`0.1 = 1/10`), while standard computer `float` numbers count in Base 2 (powers of `1/2`). In Base 2, `1/10` is a repeating endless fraction just like `1/3 = 0.33333...` in Base 10. So in binary float, `0.1 + 0.2` equals `0.30000000000000004`. One stray paisa across ten million trades breaks regulatory reconciliation and creates phantom money out of thin air. In Tantra—and every real trading ledger—**binary floats are banned for money, quantities, prices, fees, and rates**. We use `decimal.Decimal` initialized from strings.

Meanwhile, every valuation model in finance—from home loans to bonds to venture capital—reduces to one financial-calculator discipline: **cash leaving your pocket is negative (`-`), cash entering your pocket is positive (`+`)**, and rupees received tomorrow are worth less than rupees in your hand today because today's rupee could earn a return `r`.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Present Value:   PV  = FV / (1 + r)^t
Net Present Val: NPV = Sum_{t=0..N} [ CF_t / (1 + r)^t ]
IRR:             Rate r* such that NPV(r*) = 0
Level Payment:   PMT = P * [ r * (1 + r)^n ] / [ (1 + r)^n - 1 ]
```

Let us verify (a) why `Decimal("0.1")` beats float, (b) `NPV` and `IRR` of a ₹1,00,000 project returning ₹60,000 in Year 1 and ₹60,000 in Year 2 at a `10%` hurdle rate, and (c) the monthly EMI (`PMT`) on a ₹10,00,000 loan at `12%` p.a. (`1%` per month) for `12` months.

```python
from decimal import Decimal, ROUND_HALF_UP

# 1. Float corruption vs Exact Decimal
# NEVER write Decimal(0.1) — always pass strings!
d_sum = Decimal("0.1") + Decimal("0.2")
assert d_sum == Decimal("0.3"), "Exact Base-10 arithmetic holds"

# 2. NPV and IRR (exact bisection in Decimal)
cashflows = [Decimal("-100000"), Decimal("60000"), Decimal("60000")]
hurdle = Decimal("0.10")

def npv(rate: Decimal, cfs: list[Decimal]) -> Decimal:
    return sum(cf / ((Decimal("1") + rate) ** t) for t, cf in enumerate(cfs))

project_npv = npv(hurdle, cashflows)

lo, hi = Decimal("0.00"), Decimal("1.00")
for _ in range(80):
    mid = (lo + hi) / Decimal("2")
    if npv(mid, cashflows) > Decimal("0"):
        lo = mid
    else:
        hi = mid
project_irr = (lo + hi) / Decimal("2")

# 3. Monthly Loan EMI (PMT)
loan = Decimal("1000000")
r_m = Decimal("0.12") / Decimal("12")
n_m = 12
factor = (Decimal("1") + r_m) ** n_m
emi = loan * (r_m * factor) / (factor - Decimal("1"))

q2 = Decimal("0.01")
print(f"Exact Decimal Sum:   {d_sum}")
print(f"Project NPV @ 10%:   ₹{project_npv.quantize(q2, ROUND_HALF_UP):,}")
print(f"Project IRR:         {(project_irr * Decimal('100')).quantize(q2)}%")
print(f"Monthly EMI (12m):   ₹{emi.quantize(q2, ROUND_HALF_UP):,}")
```

Outputs:
- `Exact Decimal Sum:   0.3`
- `Project NPV @ 10%:   ₹4,132.23` (positive -> accept!)
- `Project IRR:         13.07%` (exceeds `10.00%` hurdle -> confirms positive NPV!)
- `Monthly EMI (12m):   ₹88,848.79`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Spreadsheet Trap: Excel/Sheets `NPV()` quirk!** In Excel and Google Sheets, `=NPV(rate, range)` discounts the **first** cell by `(1 + rate)^1`, NOT `(1 + rate)^0`! If you include `CF_0` inside Excel's `NPV()` range, every answer is wrong. Always write `=CF0 + NPV(rate, CF1:CFn)`.
- **IRR Reinvestment Illusion & Multiple IRRs:** IRR mathematically assumes intermediate cash flows are reinvested at the IRR itself (often unrealistic for a `40%` IRR project). Worse, if cash flows flip sign more than once (e.g., `-`, `+`, `-` for a mine requiring cleanup at the end), Descartes' Rule of Signs guarantees multiple IRRs can exist. When in doubt, trust **NPV**—it measures actual rupees of wealth created.
- **Hidden Float Injection:** Writing `Decimal(100.05)` passes a corrupted binary float into `Decimal`, yielding `Decimal('100.0499999999999971578290569595992565155029296875')`. Always construct from strings (`Decimal("100.05")`) or integers (`Decimal(10005) / Decimal(100)`).

---

## Step 4: The Feynman Blank-Page Checkpoint

Close this chapter, grab a blank sheet of paper, and teach the following out loud without peeking:

1. Explain to a 12-year-old why losing `50%` on a stock does **not** mean a `+50%` rebound gets you back to even—and derive the general formula `L / (1 - L)`.
2. Draw a 3-day price series (`100 -> 125 -> 100`) and show why simple returns fail time-additivity while log returns succeed, then explain why you must switch *back* to simple returns when averaging two stocks on the same day.
3. Explain why `0.1 + 0.2` fails in binary float and why every cell in a financial spreadsheet needs strict sign convention (`-` outflow, `+` inflow) and an explicit `CF_0` outside Excel's `NPV()` function.

```text
                        [ Raw Price Series P_t ]
                                   |
            +----------------------+----------------------+
            |                                             |
            v                                             v
   [ Simple Return r_t ]                         [ Log Return R_t ]
   (P_t / P_{t-1}) - 1                            ln(P_t / P_{t-1})
            |                                             |
            v                                             v
  Adds ACROSS ASSETS                            Adds ACROSS TIME
  (Portfolio Return)                           (Multi-period Growth)
            |                                             |
            +----------> [ Exact Decimal Ledger ] <-------+
                         (Zero Float Drift, Auditable)
```

---

## Tantra Verification Lab

### Lab Goal
Generate 250 days of deterministic synthetic NIFTY 50 bars using Tantra's verified data generator, compute exact `Decimal` simple returns, log returns, CAGR, Base-100 index values, and compare arithmetic mean vs. geometric mean to observe volatility drag directly. Reference script: `tantra-examples/examples/01_loading_data.py`.

### Verified Python Code

```python
from decimal import Decimal
from tantra_examples import SampleInstruments, synthetic_bars
from tantra.quant import returns, mean, std_dev

# 1. Load deterministic synthetic NIFTY 50 daily bars (250 trading days)
bars = synthetic_bars(
    SampleInstruments.NIFTY50,
    days=250,
    seed=42,
    base_price_paise=24_000,
)
closes = [Decimal(str(b.close)) for b in bars]

# 2. Tantra quant primitives (simple returns, arithmetic mean, std_dev)
simple_rets = [Decimal(str(r)) for r in returns(closes)]
arith_daily = Decimal(str(mean(simple_rets)))
vol_daily = Decimal(str(std_dev(simple_rets)))

# 3. Exact log returns and time-additivity check
log_rets = [(closes[i] / closes[i - 1]).ln() for i in range(1, len(closes))]
sum_log_rets = sum(log_rets, Decimal("0"))
direct_log_total = (closes[-1] / closes[0]).ln()
assert abs(sum_log_rets - direct_log_total) < Decimal("1e-12"), "Log additivity check"

# 4. Geometric mean, CAGR (1 trading year = 250 days), and Base-100 endpoint
n = Decimal(len(simple_rets))
geom_daily = (sum_log_rets / n).exp() - Decimal("1")
cagr = (closes[-1] / closes[0]) - Decimal("1")
base_100_end = Decimal("100") * (closes[-1] / closes[0])
approx_drag_bps = (vol_daily * vol_daily / Decimal("2")) * Decimal("10000")

print(f"Bars loaded:           {len(closes)}")
print(f"Start -> End Close:    {closes[0]:.2f} -> {closes[-1]:.2f}")
print(f"Base-100 End Index:    {base_100_end:.2f}")
print(f"Sum(log_rets) match:   {sum_log_rets:.8f} == {direct_log_total:.8f}")
print(f"Daily Arith Mean:      {arith_daily * Decimal('10000'):.4f} bps")
print(f"Daily Geom Mean:       {geom_daily * Decimal('10000'):.4f} bps")
print(f"Daily Vol Drag (~s2/2):{approx_drag_bps:.4f} bps")
print(f"Period Total Return:   {cagr * Decimal('100'):.2f}%")
```

### Expected Output
- `Bars loaded: 250`
- `Sum(log_rets)` matches `ln(closes[-1] / closes[0])` to 12+ decimal places.
- `Daily Geom Mean` is strictly **less than** `Daily Arith Mean` by approximately `(vol_daily^2) / 2` (in bps), confirming volatility drag on live synthetic price paths.
- `Base-100 End Index` equals `100 * (1 + Period Total Return)`.

### Perturbation Challenge
Before running, predict what happens if you double `days=500` with `seed=42`, or switch from `synthetic_bars` to `trending_bars`:
1. Does `abs(sum_log_rets - direct_log_total)` stay `< 1e-12`?
2. Does the gap `arith_daily - geom_daily` widen or narrow if daily volatility doubles? By what factor (`2x` or `4x`)?
Run the modified script and verify your prediction.

### Hand-in Checklist
- [ ] Zero `float` literals or `math.*` calls appear anywhere in your script.
- [ ] `sum_log_rets == ln(P_end / P_start)` assertion passes.
- [ ] You verified `arith_daily - geom_daily ~= (vol_daily^2) / 2`.

---

## Practice Problems

1. **Compounding Gap:** You invest ₹2,50,000 at `10%` p.a. for `3` years. Compute both simple FV and annual compound FV in exact `Decimal`, and find the rupee difference.
2. **Drawdown Recovery:** A mid-cap portfolio falls `-37.5%` in a market crash. What exact percentage gain is required to return to the previous peak?
3. **Basis Points & Slippage:** A fund manager executes a ₹1,20,00,000 trade and pays `12 bps` in combined brokerage, exchange fees, and impact cost. What is the exact rupee cost?
4. **Log vs. Simple Returns:** A stock moves `₹200 -> ₹250 -> ₹180`. Compute the two simple returns, the two log returns, verify that the sum of log returns equals `ln(180/200)`, and convert that sum back to exact total simple return.
5. **NPV & Hurdle Decision:** A project requires `-₹5,00,000` today and pays `+₹3,00,000` at the end of Year 1 and `+₹3,00,000` at the end of Year 2. Should you accept it if your cost of capital is `12%`? Show exact NPV.
6. **Rule of 72 Audit:** Estimate doubling time at `9%` using the Rule of 72, then compare it to exact `ln(2)/ln(1.09)`.

### Solutions

1. Simple FV = `250000 * (1 + 0.30) = ₹3,25,000.00`. Compound FV = `250000 * (1.1)^3 = 250000 * 1.331 = ₹3,32,750.00`. Interest-on-interest difference = `₹7,750.00`.
2. `L = 0.375` -> Recovery = `0.375 / (1 - 0.375) = 0.375 / 0.625 = 0.60` = **`+60.00%`**.
3. `12 bps = 12 / 10000 = 0.0012`. Cost = `12000000 * 0.0012 = ₹14,400.00`.
4. Simple: `r_1 = +25.00%`, `r_2 = -28.00%`. Log: `R_1 = ln(1.25) = +0.22314355`, `R_2 = ln(0.72) = -0.32850407`. Sum = `-0.10536052 = ln(0.90) = ln(180/200)`. Convert back: `exp(-0.10536052) - 1 = -0.10` = **`-10.00%`**.
5. `PV_1 = 300000 / 1.12 = ₹2,67,857.14`; `PV_2 = 300000 / 1.2544 = ₹2,39,158.16`. `NPV = -500000 + 267857.14 + 239158.16 = +₹7,015.31 > 0` -> **Accept**.
6. Rule of 72: `72 / 9 = 8.00` years. Exact: `ln(2) / ln(1.09) = 0.693147 / 0.086178 = 8.043` years (off by just `0.043` years, or ~16 days).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. How many basis points equal `0.35%`? | 3.5 bps | 35 bps | 350 bps | 0.35 bps | B |
| 2. A stock drops `-50%`. What gain is needed to break even? | `+50%` | `+75%` | `+100%` | `+150%` | C |
| 3. Which return type adds cleanly across time for a single asset? | Simple return | Log return | Arithmetic mean | Dividend yield | B |
| 4. Which return type must be used to compute a portfolio's weighted return across multiple stocks on the same day? | Log return | Simple return | Rule of 72 | Base-100 ratio | B |
| 5. Why is `Decimal(0.1)` unsafe in Python financial code? | It is slower than float | It converts an already-inaccurate binary float | It raises a syntax error | It rounds to an integer | B |
| 6. If a project has a positive NPV at a `10%` hurdle rate (standard single-sign-change cash flows), its IRR is: | Less than `10%` | Equal to `10%` | Greater than `10%` | Negative | C |
| 7. If daily return volatility doubles (`2x`), approximate volatility drag (`sigma^2 / 2`) increases by: | `2x` | `3x` | `4x` | `0.5x` | C |

---

## Glossary

- **Basis Point (bps):** One hundredth of one percentage point (`0.01% = 0.0001`), used to quote spreads, rates, and transaction costs without ambiguity.
- **CAGR (Compound Annual Growth Rate):** The constant annual growth rate that takes an initial value to an ending value over a multi-year period.
- **Decimal Arithmetic:** Exact Base-10 numerical representation (Python `decimal.Decimal`, Rust `rust_decimal::Decimal`) that avoids IEEE-754 binary rounding drift.
- **IRR (Internal Rate of Return):** The discount rate at which the Net Present Value (`NPV`) of a cash-flow stream equals zero.
- **Log Return:** The natural logarithm of the price ratio `ln(P_t / P_{t-1})`, additive across time.
- **NPV (Net Present Value):** The sum of all future cash flows discounted back to today minus the initial cash outlay.
- **Rule of 72:** Mental shortcut estimating years to double money as `72 / r_percent`.
- **Volatility Drag (Variance Drain):** The mathematical reduction of compound (geometric) growth below arithmetic average return caused by return variance (`~ sigma^2 / 2`).

**Next:** [1.2 — How Capital Markets Work: Exchanges, Order Books & Settlement](02-markets-microstructure.md)
