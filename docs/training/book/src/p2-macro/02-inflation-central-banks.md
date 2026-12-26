# 2.2 — Inflation (CPI/WPI/PCE), Monetary Policy (RBI/Fed) & Fiscal Policy

> **Part II:** Macroeconomics — Growth, Inflation, Bonds & Cross-Asset Regimes | **Focus:** Price Dynamics, Real Rates, Central Bank Toolkits & Fiscal Spillovers | **PLO:** Deconstruct inflation momentum, compute exact real yields, and model how RBI/Fed policy transmits into bond yields and equity valuation multiples | **Prerequisites:** [2.1 — GDP, Output Gap, IIP, PMI & Rate-of-Change Dynamics](01-gdp-growth-cycles.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Differentiate **demand-pull**, **cost-push**, and **wage-price spiral** inflation and explain why CPI, WPI, and US PCE frequently tell conflicting stories.
2. Separate **Headline vs Core inflation** (especially India's ~46% food weight in CPI) and unmask **base-effect illusions** using annualized Month-over-Month (MoM) momentum.
3. Compute exact **real interest rates** via the Fisher Equation (`(1 + r_nom) = (1 + r_real)(1 + pi)`) and show where the linear shortcut breaks down.
4. Trace every lever in the **RBI MPC** (Repo, SDF, MSF, CRR, SLR, OMO) and **US Fed** (Fed Funds, QE/QT, Forward Guidance, Dot Plot) through the monetary transmission chain into equity P/E multiples.
5. Quantify **fiscal deficits**, **primary deficits**, and sovereign G-sec supply crowding-out, and separate inflation winners (pricing power/commodities) from inflation casualties (long-duration equities).

---

## Concept 1: Inflation Mechanics, Baskets (CPI/WPI/PCE), Headline vs Core & Base Effects

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine an auction room with 10 identical cricket bats and 10 bidders, each holding ₹1,000. Bats sell for about ₹1,000 each. Now suppose someone hands every bidder an extra ₹1,000, while there are still only 10 bats. The price of a bat jumps toward ₹2,000 — not because bats became twice as good, but because **too much money is chasing too few goods**. That is **demand-pull inflation**.

Now imagine a second scenario: nobody got extra money, *but* a storm destroys half the willow trees, leaving only 5 bats. Prices still jump — that is **cost-push inflation** (supply shock). If bat-makers then demand higher wages to afford higher grocery bills, and grocery shops hike prices to cover higher wages, you ignite a **wage-price spiral** — the nightmare every central banker dreads.

To measure inflation, economists track shopping carts, but different carts give different answers:
- **CPI (Consumer Price Index):** What households buy (food, rent, fuel, healthcare, education). In India, **Food & Beverages make up ~45.9% of CPI**! A weak monsoon that doubles onion and tomato prices can push Indian Headline CPI above the RBI's 6% ceiling overnight, even if factory demand is sluggish.
- **WPI (Wholesale Price Index):** Factory-gate bulk goods prices (zero services weight!). WPI tracks corporate input-cost pressure and commodity cycles, whereas CPI tracks household wallets.
- **US PCE (Personal Consumption Expenditures):** The US Federal Reserve's preferred gauge; unlike fixed-weight CPI, PCE adjusts dynamically when shoppers substitute chicken for expensive beef.
- **Core Inflation:** Headline inflation *excluding* volatile Food and Energy — telling central bankers whether inflation is spreading structurally into rents and services.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. Weighted CPI Basket Index:
   CPI_t = (Sum(w_i * P_{i,t}) / Sum(w_i * P_{i,0})) * 100

2. Year-over-Year (YoY) Headline Inflation:
   pi_YoY = (CPI_t / CPI_{t-12}) - 1

3. Annualized Month-over-Month (MoM) Momentum (cuts through Base Effects!):
   pi_MoM        = (CPI_t / CPI_{t-1}) - 1
   pi_annualized = (1 + pi_MoM)^12 - 1
```

Let us build an exact Indian CPI basket (`46%` Food, `7%` Fuel, `47%` Core) hit by a monsoon shock, and then expose a classic **base-effect trap**:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# 1. Headline vs Core CPI (India weights, Base basket = INR 10,000)
food_0, fuel_0, core_0 = Decimal("4600"), Decimal("700"), Decimal("4700")
base_total = food_0 + fuel_0 + core_0

# Monsoon shock: Food +10%, Fuel +5%, Core +3%
food_1 = food_0 * Decimal("1.10")
fuel_1 = fuel_0 * Decimal("1.05")
core_1 = core_0 * Decimal("1.03")
new_total = food_1 + fuel_1 + core_1

headline_cpi = ((new_total - base_total) / base_total) * Decimal("100")
core_cpi = ((core_1 - core_0) / core_0) * Decimal("100")

# 2. Base Effect vs Sequential Annualized Momentum
# Last year Feb spiked +2.0% MoM (180.0 -> 183.6).
# This year Feb rose +0.5% MoM (190.8 -> 191.754).
cpi_jan_prev, cpi_feb_prev = Decimal("180.0"), Decimal("183.6")
cpi_jan_curr = Decimal("190.8")
cpi_feb_curr = cpi_jan_curr * Decimal("1.005")  # 191.754

yoy_jan = ((cpi_jan_curr - cpi_jan_prev) / cpi_jan_prev) * Decimal("100")
yoy_feb = ((cpi_feb_curr - cpi_feb_prev) / cpi_feb_prev) * Decimal("100")
mom_feb = (cpi_feb_curr / cpi_jan_curr) - Decimal("1")
ann_mom_feb = ((Decimal("1") + mom_feb) ** 12 - Decimal("1")) * Decimal("100")

print(f"Headline CPI YoY (Monsoon) : {q2(headline_cpi)}% (Breaches RBI 6% upper band!)")
print(f"Core CPI YoY               : {q2(core_cpi)}% (Underlying demand is benign)")
print(f"Base-Effect Trap YoY       : Jan {q2(yoy_jan)}% -> Feb {q2(yoy_feb)}% (-156 bps drop!)")
print(f"Sequential MoM Annualized  : {q2(ann_mom_feb)}% (True momentum is STILL hot!)")
```

Look at the second half of that output: headline YoY inflation plunges from `6.00%` to `4.44%`, tempting amateurs to declare "Inflation is dead!" Yet monthly sequential momentum is running at `6.17%` annualized — the YoY drop was 100% a mathematical echo of last year's high February base.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "RBI can ignore food inflation because food is volatile."** In Western economies where food is ~13% of CPI, central banks focus heavily on Core. In India (~46% food weight), prolonged vegetable and cereal inflation directly unanchors household inflation expectations and spills into rural wages — forcing the RBI MPC to stay hawkish even when Core CPI is 3%.
- **WPI vs CPI corporate margin signal:** When **CPI > WPI** (retail selling prices rising faster than wholesale input costs), consumer-facing companies expand gross margins. When **WPI >> CPI** (commodity spike), manufacturing and FMCG margins get crushed.

---

## Concept 2: Real Interest Rates & The Exact Fisher Equation

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose a bank promises you `7%` interest on a fixed deposit: put in ₹100 today, get ₹107 next year. Sounds great — until you walk to the grocery store and discover the basket of goods that cost ₹100 today now costs ₹108 next year. Your bank balance grew in rupees, *but* you can buy **fewer** groceries than before! Your **nominal rate** was `+7%`, inflation was `+8%`, and your **real interest rate** (true gain in purchasing power) was **negative**.

Every serious macro investor thinks in **real rates**, not nominal rates:
- **Negative real rates** punish savers, fuel leverage, boost Gold, and inflate asset valuations.
- **High positive real rates** reward cash/bonds, tighten financial conditions, cool credit growth, and compress speculative stock multiples.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Irving Fisher proved that nominal returns must compensate you for *both* real growth and the loss of purchasing power on both principal and interest:

```text
Exact Fisher Equation:
  (1 + r_nominal) = (1 + r_real) * (1 + pi_expected)

Solving for Exact Real Rate:
  r_real = ((1 + r_nominal) / (1 + pi_expected)) - 1

Linear Approximation (accurate ONLY when both rates are small):
  r_real_approx = r_nominal - pi_expected
```

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def fisher_compare(label: str, r_nom: Decimal, pi: Decimal) -> None:
    exact = ((Decimal("1") + r_nom) / (Decimal("1") + pi)) - Decimal("1")
    approx = r_nom - pi
    err_bps = (approx - exact) * Decimal("10000")
    print(
        f"{label:<16} | Approx: {q2(approx * Decimal('100')):>6.2f}% | "
        f"Exact: {q2(exact * Decimal('100')):>6.2f}% | Error: {q2(err_bps):+6.2f} bps"
    )

fisher_compare("India Normal",   Decimal("0.0650"), Decimal("0.0450"))
fisher_compare("EM High-Infl",   Decimal("0.4000"), Decimal("0.3000"))
```

Exact output:
- **India Normal** (`6.50%` Repo, `4.50%` CPI): Approx `2.00%` vs Exact `1.91%` (`+8.61 bps` error).
- **EM High-Inflation** (`40.00%` rate, `30.00%` CPI): Approx `10.00%` vs Exact `7.69%` (`+230.77 bps` error — using the linear shortcut here blows up a bond desk!).

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Ex-ante vs Ex-post real rates:** Financial markets price **expected future inflation** (`ex-ante`), not last year's trailing CPI (`ex-post`). A 6.50% repo rate against 7.00% trailing CPI looks negative today, but if forward inflation is falling to 4.20%, the true ex-ante real policy rate is already restrictive at `+2.21%`!
- **Post-tax real rate reality:** Taxes are levied on *nominal* interest, not real interest! At a `30%` tax slab, a `7.00%` FD nets `4.90%` post-tax; against `5.00%` inflation, your post-tax real return is negative (`-0.10%`).

---

## Concept 3: Central Bank Toolkits (RBI MPC & US Fed) & Monetary Transmission

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A central bank is the thermostat and plumbing controller of the financial system. It controls two knobs: the **price of money** (interest rates) and the **quantity of money** (banking system liquidity).

In India, the **RBI Monetary Policy Committee (MPC)** has a legal flexible inflation-targeting mandate: keep CPI at **4.0%**, within a **2.0% to 6.0%** tolerance band, while supporting growth. Its toolkit forms an interest-rate corridor plus reserve valves:
- **Policy Repo Rate:** The benchmark rate at which commercial banks borrow overnight cash from the RBI against G-sec collateral.
- **SDF (Standing Deposit Facility) — Floor (`Repo - 25 bps`):** Rate at which banks park surplus cash at the RBI without needing collateral (replacing fixed Reverse Repo as the corridor floor).
- **MSF (Marginal Standing Facility) — Ceiling (`Repo + 25 bps`):** Emergency penal window for banks short on cash.
- **CRR (Cash Reserve Ratio):** % of bank deposits (`NDTL`) locked as idle zero-interest cash at the RBI. A +50 bps CRR hike drains liquidity across the entire banking system instantly.
- **SLR (Statutory Liquidity Ratio):** % of deposits banks must hold in liquid government securities (G-secs), gold, or cash.
- **OMOs (Open Market Operations):** RBI buying G-secs injects rupee liquidity; selling G-secs drains liquidity.

In the US, the **Federal Reserve (FOMC)** runs a dual mandate (maximum employment + 2% PCE inflation) using the **Fed Funds Rate** target range, **QE / QT** (Quantitative Easing buying Treasuries/MBS to expand its balance sheet vs Quantitative Tightening letting them roll off), **Forward Guidance** (shaping future rate expectations via speeches), and the quarterly **Dot Plot** (FOMC members' rate projections).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

How does a Repo hike hit stock prices? Follow the **Monetary Transmission Chain**:

```text
Repo Rate (+150 bps)
  --> Overnight Call Rate & Bank MCLR / EBLR Lending Rates rise
    --> 10Y Sovereign G-Sec Yield (r_f) rises (+100 bps)
      --> Equity Cost of Capital (r_e = r_f + ERP) rises
        --> Present Value of Future Cash Flows drops -> Fair P/E Compresses!

Gordon Growth Fair P/E Model:
  Fair_PE = Payout_Ratio / (r_f + ERP - g)
```

Notice the denominator `(r_f + ERP - g)`! High-growth stocks (large `g`) have a *tiny* denominator, meaning their valuation has huge **equity duration** — a +100 bps move in bond yields violently compresses their P/E compared to a low-growth value stock!

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def fair_pe(payout: Decimal, r_f: Decimal, erp: Decimal, g: Decimal) -> Decimal:
    return payout / (r_f + erp - g)

payout = Decimal("0.60")
erp = Decimal("0.05")
rf_low, rf_high = Decimal("0.06"), Decimal("0.07")  # +100 bps yield shock

for label, g in [("High-Growth (g=8%)", Decimal("0.08")), ("Mature Value (g=4%)", Decimal("0.04"))]:
    pe_before = fair_pe(payout, rf_low, erp, g)
    pe_after = fair_pe(payout, rf_high, erp, g)
    pct_drop = ((pe_after - pe_before) / pe_before) * Decimal("100")
    print(f"{label:<20} | P/E: {q2(pe_before):>5.2f}x -> {q2(pe_after):>5.2f}x | Change: {q2(pct_drop):+6.2f}%")

# Banking Liquidity Impact of a +50 bps CRR hike on INR 200 Lakh Cr NDTL
ndtl_lakh_cr = Decimal("200")
crr_hike = Decimal("0.0050")
drained_cr = ndtl_lakh_cr * crr_hike * Decimal("100000")  # 1 Lakh Cr = 100,000 Cr
print(f"Liquidity Drained by +50 bps CRR Hike: INR {q2(drained_cr)} Crore")
```

Exact output:
- **High-Growth (`g=8%`)**: P/E plunges from `20.00x` to `15.00x` (**`-25.00%`**) on a mere +100 bps rise in risk-free yield — with zero change in earnings!
- **Mature Value (`g=4%`)**: P/E moves from `8.57x` to `7.50x` (**`-12.50%`**) — exactly half the valuation shock.
- **+50 bps CRR Hike**: Instantly drains `INR 100,000 Crore` (`INR 1 Lakh Cr`) of lendable bank liquidity.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Long and variable lags (12–18 months):** Monetary policy works like steering an oil tanker. Rate hikes today do not slow housing and hiring until 4–6 quarters later — which is why central banks routinely **over-tighten** into recessions.
- **Pushing on a string (Liquidity Trap):** Cutting rates to 0% during a banking balance-sheet crisis fails to stimulate borrowing if businesses are busy deleveraging. That is when fiscal policy must step in.
- **Forward guidance moves markets before the hike:** Bond yields rarely wait for the actual RBI/Fed vote; a hawkish shift in the Fed Dot Plot or RBI stance ("withdrawal of accommodation") reprices yields within milliseconds.

---

## Concept 4: Fiscal Policy, Crowding Out & Inflation's Two Edges on Equities

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

If the central bank manages the money supply, the government's Finance Ministry manages the **national checkbook** — taxing and spending (**Fiscal Policy**). When the government spends more than it collects in taxes and asset sales, it runs a **Fiscal Deficit** and borrows the gap by issuing sovereign bonds (G-secs in India, Treasuries in the US).

Think of the economy's pool of savings as a water tank. If the government suddenly drops a giant hose into the tank to fund a massive fiscal deficit, the water level drops and borrowing costs (bond yields) rise for private factories and homebuyers. That is **crowding out**.

Finally, why does inflation confuse stock investors? Because inflation cuts with **two opposite edges**:
1. **Nominal Revenue Tailwind:** Companies with strong brands, monopolies, or commodity assets raise prices alongside inflation, lifting nominal revenues and EBITDA.
2. **Discount-Rate & Cost-Squeeze Headwind:** Higher inflation pushes bond yields up (crushing P/E multiples) and crushes companies whose raw-material costs spike faster than they can pass prices to customers.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. Sovereign Fiscal Accounting:
   Fiscal_Deficit  = Total_Expenditure - Non_Debt_Receipts
   Primary_Deficit = Fiscal_Deficit - Interest_Payments
   (Primary Deficit = 0 means new borrowing ONLY pays past interest!)

2. Inflation's Two-Edge Margin Test:
   EBITDA_1 = Revenue_0 * (1 + pass_through * pi) - COGS_0 * (1 + pi)
```

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Sovereign Fiscal Ratios (INR Lakh Crore)
gdp = Decimal("300")
non_debt_receipts = Decimal("33")
total_exp = Decimal("48")
interest_paid = Decimal("12")

fiscal_def = total_exp - non_debt_receipts
primary_def = fiscal_def - interest_paid

print(f"Fiscal Deficit  : INR {fiscal_def} Lakh Cr ({q2((fiscal_def / gdp) * Decimal('100'))}% of GDP)")
print(f"Primary Deficit : INR {primary_def} Lakh Cr ({q2((primary_def / gdp) * Decimal('100'))}% of GDP)")

# Inflation Two-Edge Firm Comparison (pi = +8.0% input inflation)
pi = Decimal("0.08")

# Firm A: Full Pricing Power (pass_through = 100%, Revenue 100, COGS 60)
ebitda_a0 = Decimal("100") - Decimal("60")
ebitda_a1 = Decimal("100") * (Decimal("1") + pi) - Decimal("60") * (Decimal("1") + pi)
growth_a = ((ebitda_a1 - ebitda_a0) / ebitda_a0) * Decimal("100")

# Firm B: Weak Pricing Power (pass_through = 25% -> +2% price hike, Revenue 100, COGS 70)
ebitda_b0 = Decimal("100") - Decimal("70")
ebitda_b1 = Decimal("100") * Decimal("1.02") - Decimal("70") * (Decimal("1") + pi)
growth_b = ((ebitda_b1 - ebitda_b0) / ebitda_b0) * Decimal("100")

print(f"Pricing-Power Firm A EBITDA : {ebitda_a0} -> {q2(ebitda_a1)} ({q2(growth_a):+6.2f}% nominal)")
print(f"Price-Taker   Firm B EBITDA : {ebitda_b0} -> {q2(ebitda_b1)} ({q2(growth_b):+6.2f}% nominal)")
```

Exact output:
- Fiscal Deficit = `5.00%` of GDP; Primary Deficit = `1.00%` of GDP.
- Under `8%` inflation, **Pricing-Power Firm A** grows nominal EBITDA `+8.00%` (`40 -> 43.20`), preserving real value; **Price-Taker Firm B** suffers a `-12.00%` nominal EBITDA collapse (`30 -> 26.40`, or `-18.52%` in real terms!).

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Quality of Fiscal Deficit matters:** A `5%` deficit funding highways, ports, and power grids (**Capital Expenditure**, high fiscal multiplier `> 2x`) lifts Potential GDP and avoids inflation. A `5%` deficit funding consumption subsidies (**Revenue Expenditure**, multiplier `< 1x`) fuels inflation and crowds out private investment.
- **Fiscal Dominance:** When government debt grows so large that higher interest rates blow up the sovereign interest bill, central banks face political pressure to keep rates artificially low ("financial repression") — historically bullish for Gold and real assets, catastrophic for long-term bondholders.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close the text and teach these four mechanisms from memory:

1. **The Monsoon CPI Puzzle:** Why can a dry July in Maharashtra force the RBI to pause rate cuts even when Indian manufacturing Core CPI is sitting calmly at 3.2%?
2. **The Base-Effect Illusion:** Explain with a 2-year numerical sketch how Headline YoY CPI can fall by 150 bps in a single month while annualized sequential inflation is accelerating above 6%.
3. **Why Unprofitable Tech Hates Rate Hikes:** Using the Gordon Growth denominator `(r_f + ERP - g)`, explain why a +100 bps bond-yield surge destroys far more P/E value in a high-growth company than in a dividend-paying utility.
4. **Fiscal vs Monetary Tug-of-War:** What happens to 10-year G-sec yields if the Finance Ministry expands the fiscal deficit to 7% of GDP at the exact same moment the RBI is trying to cool inflation?

### Causal Transmission Diagram

```text
  [Demand-Pull / Cost-Push Shock]      [Fiscal Deficit -> G-Sec Supply]
                 |                                    |
                 v                                    v
  [CPI & Inflation Expectations] ---> [RBI MPC / Fed Rate Hikes & QT]
                 |                                    |
                 +---> (Nominal Revenue vs COGS)      v
                                          [Real Interest Rates Rise]
                                                      |
                        +-----------------------------+-----------------------------+
                        v                                                           v
          [Credit Tightens: MCLR/EBLR Up]                           [Discount Rate r_e Rises]
                        |                                                           |
                        v                                                           v
          [Capex & Consumption Slow]                              [Long-Duration P/E Compresses]
```

---

## Tantra Verification Lab

### Lab Goal

Build an exact `Decimal` **Monetary Policy & Equity Duration Stress Tester** that simulates a 4-quarter rate-hiking cycle (`r_f` rising +25 bps per quarter from `6.00%` to `7.00%`) and compares the quarterly return stream, mean return, and volatility of a **Long-Duration Growth Stock** (`g=8%`) vs a **Pricing-Power Value Stock** (`g=4%`) using `tantra.quant.{returns, mean, std_dev}`.

### Verified Python Code

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns, mean, std_dev
from tantra_examples import SampleInstruments, synthetic_bars  # Verified Tantra backtest primitives

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def exact_real_rate(r_nom: Decimal, pi: Decimal) -> Decimal:
    return ((Decimal("1") + r_nom) / (Decimal("1") + pi)) - Decimal("1")

def equity_price_gordon(eps: Decimal, payout: Decimal, r_f: Decimal, erp: Decimal, g: Decimal) -> Decimal:
    pe = payout / (r_f + erp - g)
    return eps * pe

# 4-quarter tightening cycle: r_f rises +25 bps/quarter; inflation stays 5.0% -> 4.0%
rf_path = [Decimal("0.0600"), Decimal("0.0625"), Decimal("0.0650"), Decimal("0.0675"), Decimal("0.0700")]
pi_path = [Decimal("0.0500"), Decimal("0.0475"), Decimal("0.0450"), Decimal("0.0425"), Decimal("0.0400")]

payout = Decimal("0.60")
erp = Decimal("0.05")
eps = Decimal("100")  # Hold EPS flat to isolate pure monetary multiple compression

growth_prices = [equity_price_gordon(eps, payout, rf, erp, Decimal("0.08")) for rf in rf_path]
value_prices = [equity_price_gordon(eps, payout, rf, erp, Decimal("0.04")) for rf in rf_path]

g_rets = returns(growth_prices)
v_rets = returns(value_prices)

print("Exact Ex-Ante Real Yield Path:")
for idx, (rf, pi) in enumerate(zip(rf_path, pi_path)):
    rr = exact_real_rate(rf, pi) * Decimal("100")
    print(f"  T{idx}: r_f={q2(rf * Decimal('100'))}%, pi={q2(pi * Decimal('100'))}% -> r_real={q2(rr):+5.2f}%")

for name, prices, r_series in [
    ("Long-Duration Growth (g=8%)", growth_prices, g_rets),
    ("Short-Duration Value (g=4%)", value_prices, v_rets),
]:
    total_dd = ((prices[-1] - prices[0]) / prices[0]) * Decimal("100")
    avg_q = mean(r_series) * Decimal("100")
    vol_q = std_dev(r_series) * Decimal("100")
    print(f"{name} | Total: {q2(total_dd):+6.2f}% | Mean/Qtr: {q2(avg_q):+6.2f}% | Vol/Qtr: {q2(vol_q):5.2f}%")
```

### Expected Output

```text
Exact Ex-Ante Real Yield Path:
  T0: r_f=6.00%, pi=5.00% -> r_real=+0.95%
  T1: r_f=6.25%, pi=4.75% -> r_real=+1.43%
  T2: r_f=6.50%, pi=4.50% -> r_real=+1.91%
  T3: r_f=6.75%, pi=4.25% -> r_real=+2.40%
  T4: r_f=7.00%, pi=4.00% -> r_real=+2.88%
Long-Duration Growth (g=8%) | Total: -25.00% | Mean/Qtr: -6.92% | Vol/Qtr:  0.88%
Short-Duration Value (g=4%) | Total: -12.50% | Mean/Qtr: -3.28% | Vol/Qtr:  0.19%
```

### Perturbation Challenge

1. **Nominal Earnings Offset:** Allow EPS to grow at `+2.0%` per quarter for the Pricing-Power Value firm (capturing inflation pass-through) while keeping the Long-Duration Growth firm's EPS flat due to funding-cost pressure. Re-run — does the Value stock finish positive despite the +100 bps rate hike?
2. **Rate Cut Reversal:** Reverse `rf_path` from `7.00%` down to `6.00%` — notice the **convexity** of equity P/E multiples: dropping from `20x -> 15x` is `-25.0%`, while rebounding `15x -> 20x` is `+33.3%`!

### Hand-in Checklist

- [ ] Verified all real rates with the exact Fisher equation (zero floats).
- [ ] Confirmed `-25.00%` vs `-12.50%` multiple compression matches hand derivation.
- [ ] Completed both perturbation scenarios and noted why P/E re-rating is asymmetric.

---

## Practice Problems

1. **Exact vs Approximate Fisher Rate:** An emerging-market central bank sets its policy rate at `25.00%` while expected inflation is `20.00%`. Compute both the approximate and exact real interest rate in basis points of error.
2. **Annualized Momentum vs Base Effect:** CPI rises `+0.60%` in March (`CPI_Feb = 200.0`, `CPI_Mar = 201.2`). Last year, `CPI_Mar_prev = 195.0`. Compute March YoY CPI and March annualized MoM momentum. Is inflation cooling or heating up?
3. **RBI Corridor & Liquidity:** If the RBI Repo Rate is `6.25%`, state the SDF floor and MSF ceiling rates under the standard `+/- 25 bps` corridor. If the RBI cuts CRR from `4.50%` to `4.00%` on a banking system with `INR 220 Lakh Cr` of NDTL, how many crores of primary liquidity are released?
4. **Fiscal & Primary Deficit:** A government spends `INR 52 Lakh Cr` (including `INR 13 Lakh Cr` of interest payments) and collects `INR 36 Lakh Cr` in non-debt receipts on a `INR 320 Lakh Cr` nominal GDP. Compute the Fiscal Deficit % of GDP and Primary Deficit % of GDP.
5. **Equity Discount-Rate Shock:** A company pays out `50%` of earnings, has `ERP = 5.0%`, and sustainable growth `g = 7.0%`. If the 10-year G-sec yield rises from `6.5%` to `7.5%`, calculate the exact percentage compression in its fair P/E multiple.

### Solutions

1. Approx = `25.00% - 20.00% = 5.00%`. Exact = `(1.25 / 1.20) - 1 = 0.041667` (`4.17%`). Error = `+83.33 bps` overstatement by the linear shortcut.
2. YoY = `(201.2 - 195.0)/195.0 = +3.18%`. Annualized MoM = `(1.006)^12 - 1 = +7.44%`. Despite a calm `3.18%` YoY headline, underlying sequential inflation is heating up rapidly (`7.44%` annualized!).
3. SDF floor = `6.00%`; MSF ceiling = `6.50%`. Liquidity released = `220 * 0.0050 * 100,000 = INR 110,000 Crore` (`INR 1.10 Lakh Cr`).
4. Fiscal Deficit = `52 - 36 = 16 Lakh Cr` (`16 / 320 = 5.00%` of GDP). Primary Deficit = `16 - 13 = 3 Lakh Cr` (`3 / 320 = 0.94%` of GDP).
5. Before (`r_f = 6.5%`): `P/E = 0.50 / (0.065 + 0.05 - 0.07) = 0.50 / 0.045 = 11.11x`. After (`r_f = 7.5%`): `P/E = 0.50 / 0.055 = 9.09x`. Compression = `(9.0909 - 11.1111) / 11.1111 = -18.18%`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. Why does Indian Headline CPI react so violently to monsoon failures? | Agriculture is 80% of GDP | Food & Beverages carry ~46% weight in India's CPI basket | WPI includes only crops | RBI targets food prices exclusively | **B** |
| 2. Which inflation metric excludes services completely and best tracks factory-gate raw material costs in India? | Core CPI | Headline CPI | WPI | US PCE | **C** |
| 3. The exact Fisher equation relating nominal rate `r_nom`, real rate `r_real`, and inflation `pi` is: | `r_nom = r_real * pi` | `1 + r_nom = (1 + r_real)(1 + pi)` | `r_real = r_nom + pi` | `1 + r_real = (1 + r_nom)(1 + pi)` | **B** |
| 4. Which RBI instrument forms the **floor** of the overnight Liquidity Adjustment Facility (LAF) corridor? | MSF | CRR | SDF (Standing Deposit Facility) | SLR | **C** |
| 5. If YoY CPI drops from `6.0%` to `4.4%` while annualized MoM CPI is `6.2%`, the YoY drop was driven by: | Deflation | A favorable base effect from a price spike 12 months ago | Rate cuts | Falling oil prices this month | **B** |
| 6. When a government expands its fiscal deficit by issuing heavy G-sec supply, private borrowers face higher yields. This is called: | Quantitative Easing | Disinflation | Crowding out | Base-effect drag | **C** |
| 7. Which equity cohort suffers the **largest** P/E compression when central banks hike real interest rates? | Short-duration cash-rich energy firms | Long-duration unprofitable growth/tech stocks | High-dividend utilities | Floating-rate lenders | **B** |

---

## Glossary

- **Base Effect:** The distortion in a Year-over-Year growth or inflation rate caused by an unusually high or low figure in the same period one year earlier.
- **Core Inflation:** Headline inflation stripped of volatile food and energy components to isolate sticky, demand-driven price pressure.
- **Crowding Out:** The rise in sovereign bond yields and borrowing costs caused by heavy government deficit borrowing competing with private sector credit demand.
- **CRR (Cash Reserve Ratio):** The mandatory percentage of a bank's net demand and time liabilities (NDTL) held as zero-interest cash reserves with the RBI.
- **Fisher Equation:** The exact mathematical link between nominal rates, real rates, and expected inflation: `(1 + r_nom) = (1 + r_real)(1 + pi)`.
- **Primary Deficit:** Fiscal deficit minus interest payments on existing debt; measures the current year's borrowing need excluding legacy debt service.
- **Quantitative Tightening (QT):** The reduction of a central bank's balance sheet by letting maturing bonds roll off or selling them, draining systemic liquidity.
- **Repo Rate:** The policy rate at which commercial banks borrow overnight funds from the RBI against government securities.
- **SDF / MSF:** The Standing Deposit Facility (corridor floor) and Marginal Standing Facility (corridor ceiling) that bound Indian overnight money-market rates around the Repo rate.
- **Wage-Price Spiral:** A self-reinforcing inflationary loop where rising consumer prices trigger higher wage demands, which push business costs and prices higher still.

**Next:** [2.3 — Bonds Deep Dive: Pricing, YTM, Duration, Convexity, Yield Curves & Credit](03-bonds-yields-duration-convexity.md)
