# 2.3 — Bonds Deep Dive: Pricing, YTM, Duration, Convexity, Yield Curves & Credit

> **Part II:** Macroeconomics — Growth, Inflation, Bonds & Cross-Asset Regimes | **Focus:** Fixed-Income Valuation, Risk Sensitivities, Curve Dynamics & Credit Spreads | **PLO:** Price sovereign and corporate bonds from scratch in exact `Decimal`, compute YTM, Duration, DV01, and Convexity, and decode yield-curve and credit-spread macro signals | **Prerequisites:** [2.2 — Inflation (CPI/WPI/PCE), Monetary Policy (RBI/Fed) & Fiscal Policy](02-inflation-central-banks.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Explain why sovereign bond yields act as the **gravity well of finance** and price annual or semi-annual coupon bonds from first principles, distinguishing **Clean Price**, **Dirty Price**, and **Accrued Interest**.
2. Compute and contrast **Coupon Rate**, **Current Yield**, **Yield to Maturity (YTM)** via exact `Decimal` bisection, and extract **Implied Forward Rates** from a zero-coupon spot curve.
3. Derive **Macaulay Duration**, **Modified Duration**, **DV01 (PVBP)**, and **Convexity**, proving why bond prices gain *more* on yield drops than they lose on equal yield spikes.
4. Classify the four yield-curve regime shifts (**Bull/Bear Steepener** and **Bull/Bear Flattener**), diagnose yield-curve inversions, and map each shift to equity leadership.
5. Analyze **Credit Spreads**, rating migration (AAA -> BBB -> High Yield), and **Breakeven Inflation** from inflation-linked bonds (TIPS / Indian IIBs).

---

## Concept 1: The Gravity Well — Bond Pricing Engine, Clean vs Dirty Price & Accrued Interest

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine every asset on Earth — stocks, apartments, startups, farmland — is tied by an elastic rope to the **risk-free government bond yield** (the 10-year Indian G-Sec or 10-year US Treasury). If the government pays you a guaranteed `7%` for doing nothing, why would you pay a rich price for a risky stock earning `7%`? When bond yields rise, gravity pulls every other asset's valuation downward. When bond yields fall, assets float upward. That is why Warren Buffett called interest rates "the gravity of finance."

A bond itself is simply an IOU with scheduled cash flows: fixed **coupon payments (`C`)** every year (or every 6 months), plus your **Face Value (`FV`, e.g., ₹1,000)** returned at maturity.

Why does a bond's price move **inversely** to yields? Suppose you own a bond paying `₹80/year` (8% coupon). Tomorrow, the government issues new bonds paying `₹100/year` (10% yield). Nobody will pay you ₹1,000 for your old ₹80 bond! You must discount its price below ₹1,000 until the buyer's total return matches 10%.
- `Yield == Coupon` -> **Par Bond** (`Price = FV`)
- `Yield > Coupon` -> **Discount Bond** (`Price < FV`)
- `Yield < Coupon` -> **Premium Bond** (`Price > FV`)

One crucial market-plumbing detail: bond coupons are paid every 6 months, but bonds trade every day. If you sell a bond 45 days after the last coupon date, you earned 45 days of interest that hasn't been paid yet. The buyer must reimburse you for that **Accrued Interest** on top of the quoted **Clean Price**, paying the full **Dirty (Invoice) Price**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. Annual Coupon Bond Price:
   P = Sum_{t=1}^{n} [ C / (1 + y)^t ] + FV / (1 + y)^n

2. Semi-Annual Bond Price (Standard for Indian G-Secs & US Treasuries, m = 2):
   P = Sum_{t=1}^{2n} [ (C/2) / (1 + y/2)^t ] + FV / (1 + y/2)^(2n)

3. Accrued Interest & Dirty Price (30/360 Indian G-Sec convention):
   Accrued_Interest = (C / m) * (Days_Since_Last_Coupon / Days_In_Coupon_Period)
   Dirty_Price      = Clean_Price + Accrued_Interest
```

Let us price a `3-year, 8% annual coupon bond` (`FV = INR 1,000`) at 6%, 8%, and 10% yields, plus a `2-year, 8% semi-annual G-Sec` at 10% yield with 45 days of accrued interest:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def bond_price(fv: Decimal, coupon_rate: Decimal, ytm: Decimal, years: int, freq: int = 1) -> Decimal:
    n_periods = years * freq
    c = fv * coupon_rate / Decimal(freq)
    r = ytm / Decimal(freq)
    pv = Decimal("0")
    for t in range(1, n_periods + 1):
        cf = c + (fv if t == n_periods else Decimal("0"))
        pv += cf / ((Decimal("1") + r) ** t)
    return pv

fv = Decimal("1000")
c_rate = Decimal("0.08")

for label, y in [("Premium (6%)", Decimal("0.06")), ("Par (8%)", Decimal("0.08")), ("Discount (10%)", Decimal("0.10"))]:
    p = bond_price(fv, c_rate, y, years=3, freq=1)
    print(f"3Y 8% Annual Bond @ {label:<14}: INR {q2(p)}")

# Semi-annual 2Y 8% G-Sec at 10% YTM, bought 45 days into a 180-day coupon period
clean_p = bond_price(fv, c_rate, Decimal("0.10"), years=2, freq=2)
accrued = (fv * c_rate / Decimal("2")) * (Decimal("45") / Decimal("180"))
dirty_p = clean_p + accrued
print(f"2Y Semi-Annual Clean: INR {q2(clean_p)} | Accrued (45d): INR {q2(accrued)} | Dirty: INR {q2(dirty_p)}")
```

Exact output:
- 3Y 8% Annual Bond: `@ 6%` = `INR 1,053.46`, `@ 8%` = `INR 1,000.00`, `@ 10%` = `INR 950.26`.
- 2Y 8% Semi-Annual G-Sec `@ 10%`: Clean Price = `INR 964.54`, Accrued Interest = `INR 10.00`, Dirty (Invoice) Price = `INR 974.54`.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "A discount bond is a bargain and a premium bond is overpriced."** False! Two identical-maturity sovereign bonds — one with a 5% coupon trading at ₹910 and one with a 9% coupon trading at ₹1,080 — can have the exact same **YTM** of 7.00%. Always compare **YTM**, never raw Rupee prices.
- **Sawtooth Clean vs Dirty Price:** Financial screens quote **Clean Price** so bond charts do not show artificial jagged sawtooth drops every 6 months on coupon-payment days. Your settlement bank account, however, always pays the **Dirty Price**.

---

## Concept 2: Yield Measures — Coupon, Current Yield, YTM (IRR) & Implied Forward Rates

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you buy our 3-year ₹80-coupon bond for **₹950.26**. What return are you actually earning?
- **Coupon Rate (`8.00%`):** Just the face-value sticker (`80 / 1,000`). Ignores what you actually paid!
- **Current Yield (`8.42%`):** Annual coupon divided by price (`80 / 950.26`). Better, *but* it ignores the extra `₹49.74` capital gain you automatically pocket when the bond pays back `₹1,000` at maturity ("pull to par").
- **Yield to Maturity (`10.00%`):** The bond's true **Internal Rate of Return (IRR)** — the single discount rate `y` that makes the present value of *all* coupons plus principal equal today's market price.

Now imagine you see two zero-coupon government yields: a 1-year G-Sec yields `6.50%` and a 2-year G-Sec yields `7.00%`. You have a choice: lock in `7.00%` for two years, OR invest at `6.50%` for Year 1 and roll into a new 1-year bond in Year 2. For there to be no free lunch (no arbitrage), the market is implicitly predicting that the 1-year rate *one year from today* — the **Implied Forward Rate (`f_{1,2}`)** — must be roughly `7.50%`!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. Yield Hierarchy for a Discount Bond (Price < FV):
   Coupon_Rate < Current_Yield < YTM
   (Reversed for a Premium Bond: Coupon_Rate > Current_Yield > YTM)

2. Implied 1-Year Forward Rate (from Year 1 to Year 2):
   (1 + s_2)^2 = (1 + s_1) * (1 + f_{1,2})
   f_{1,2}     = ((1 + s_2)^2 / (1 + s_1)) - 1
```

Because YTM has no closed-form algebraic inverse for multi-period coupon bonds, quants solve for YTM numerically. Using **bisection in pure `Decimal`** guarantees monotonic convergence without ever touching a float:

```python
from decimal import Decimal, ROUND_HALF_UP

def bond_price_annual(fv: Decimal, c: Decimal, y: Decimal, n: int) -> Decimal:
    pv = Decimal("0")
    for t in range(1, n + 1):
        cf = c + (fv if t == n else Decimal("0"))
        pv += cf / ((Decimal("1") + y) ** t)
    return pv

def solve_ytm_bisection(target_price: Decimal, fv: Decimal, c: Decimal, n: int) -> Decimal:
    lo, hi = Decimal("-0.50"), Decimal("1.00")
    for _ in range(100):
        mid = (lo + hi) / Decimal("2")
        p_mid = bond_price_annual(fv, c, mid, n)
        if p_mid > target_price:
            lo = mid  # Yield too low -> raise lower bound
        else:
            hi = mid  # Yield too high -> lower upper bound
    return (lo + hi) / Decimal("2")

price_mkt = Decimal("950.26296018")
ytm = solve_ytm_bisection(price_mkt, Decimal("1000"), Decimal("80"), 3)
current_yield = Decimal("80") / price_mkt

# Implied Forward Rate from Spot Curve: s1 = 6.50%, s2 = 7.00%
s1, s2 = Decimal("0.0650"), Decimal("0.0700")
f_1_2 = (((Decimal("1") + s2) ** 2) / (Decimal("1") + s1)) - Decimal("1")

print(f"Current Yield       : {(current_yield * Decimal('100')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}%")
print(f"Solved YTM (Exact)  : {(ytm * Decimal('100')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}%")
print(f"Implied Forward f12 : {(f_1_2 * Decimal('100')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}%")
```

Exact output: Current Yield = `8.42%`, Solved YTM = `10.00%`, Implied Forward Rate `f_{1,2}` = `7.50%`.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **The Hidden Reinvestment Assumption of YTM:** You only realize the stated YTM if you (a) hold the bond to maturity, (b) the issuer does not default, AND (c) you reinvest every intermediate coupon at the exact same YTM! If rates fall to 4%, coupons get reinvested at 4%, dragging your realized return below YTM. Only a **Zero-Coupon Bond** has zero reinvestment risk.
- **Implied Forwards are NOT pure forecasts:** Forward rates equal expected future spot rates *plus* a **term premium** (extra yield investors demand for locking money away longer). A `7.50%` forward rate does not guarantee the RBI will hike to `7.50%`.

---

## Concept 3: Price Sensitivity — Duration, DV01 & Convexity (The Seesaw & The Trampoline)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine laying a bond's cash flows as gold coins along a wooden seesaw plank marked in years (`1, 2, 3, ...`). Small coupon coins sit at years 1 and 2; a giant principal gold brick sits at year 3. Where must you place the fulcrum so the plank balances perfectly? That balance point in years is **Macaulay Duration** — the present-value-weighted average time until you get your money back!
- A **Zero-Coupon Bond** has all its weight at maturity, so `Macaulay Duration == Maturity`.
- A **Coupon Bond** returns some cash early, pulling the balance point closer to today (`Macaulay Duration < Maturity`).

Now tilt that seesaw: **Modified Duration** tells you the approximate % price change for a 1% change in yield (`%ΔP ≈ -ModDur * Δy`), while **DV01 (Dollar/Rupee Value of 1 Basis Point)** tells a bond desk the exact rupee P&L for a `0.01%` (`1 bp`) yield move.

Here is the secret magic of option-free bonds: the price-yield relationship is **not a straight line** — it curves upward like a **trampoline**! That curvature is **Convexity**. Because the curve bends upward away from the straight tangent line (Duration), **bond prices rise MORE when yields fall than they drop when yields rise by the exact same amount!** Convexity is a mathematical free airbag for long-bond holders.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. Macaulay Duration (Years):
   MacDur = Sum_{t=1}^{n} [ t * PV(CF_t) ] / P

2. Modified Duration (Annual compounding; divide by 1 + y/m for freq m):
   ModDur = MacDur / (1 + y)

3. DV01 (Rupee risk per 1 bp = 0.0001 yield shift):
   DV01 = ModDur * P * 0.0001

4. Convexity (Annual compounding):
   Convexity = Sum_{t=1}^{n} [ t * (t + 1) * PV(CF_t) ] / (P * (1 + y)^2)

5. Second-Order Taylor Price Approximation:
   %Delta_P ≈ (-ModDur * Delta_y) + 0.5 * Convexity * (Delta_y)^2
```

Let us compute all four metrics for our `3-year, 8% annual bond @ 10% YTM` (`P = INR 950.26`) and stress-test a massive `+/- 200 bps` yield shock:

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

fv, c, y, n = Decimal("1000"), Decimal("80"), Decimal("0.10"), 3

p = Decimal("0")
mac_num = Decimal("0")
conv_num = Decimal("0")

for t in range(1, n + 1):
    cf = c + (fv if t == n else Decimal("0"))
    pv = cf / ((Decimal("1") + y) ** t)
    p += pv
    mac_num += Decimal(t) * pv
    conv_num += Decimal(t * (t + 1)) * pv

mac_dur = mac_num / p
mod_dur = mac_dur / (Decimal("1") + y)
dv01 = mod_dur * p * Decimal("0.0001")
convexity = conv_num / (p * ((Decimal("1") + y) ** 2))

print(f"Price: INR {q2(p)} | MacDur: {q2(mac_dur)}y | ModDur: {q2(mod_dur)} | DV01: INR {q2(dv01)} | Conv: {q2(convexity)}")

# Compare Exact vs Duration-only vs Duration+Convexity on +200 bps and -200 bps shocks
for dy in [Decimal("0.02"), Decimal("-0.02")]:
    p_new = sum(
        (c + (fv if t == n else Decimal("0"))) / ((Decimal("1") + y + dy) ** t)
        for t in range(1, n + 1)
    )
    exact_pct = ((p_new - p) / p) * Decimal("100")
    dur_only = (-mod_dur * dy) * Decimal("100")
    dur_conv = ((-mod_dur * dy) + Decimal("0.5") * convexity * (dy ** 2)) * Decimal("100")
    print(
        f"Shock {dy * Decimal('10000'):+5.0f} bps | Exact: {q2(exact_pct):+6.2f}% | "
        f"Dur-Only: {q2(dur_only):+6.2f}% | Dur+Conv: {q2(dur_conv):+6.2f}%"
    )
```

Exact output:
- `Price = INR 950.26`, `MacDur = 2.78y`, `ModDur = 2.52`, `DV01 = INR 0.24` (or `INR 23,993` per 1 bp on an `INR 10 Crore` face position!), `Convexity = 8.94`.
- **`+200 bps` shock (`y = 12%`)**: Exact `-4.88%` vs Dur-Only `-5.05%` vs Dur+Conv **`-4.87%`**.
- **`-200 bps` shock (`y = 8%`)**: Exact `+5.23%` vs Dur-Only `+5.05%` vs Dur+Conv **`+5.23%`**.
Notice the trampoline: identical 200 bps moves yield `+5.23%` upside vs `-4.88%` downside!

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Negative Convexity Trap (Callable Bonds & MBS):** If a corporate bond is *callable* (or a US mortgage can be refinanced by homeowners), when yields fall the issuer calls the bond back at par — capping your upside right when you want the trampoline! Callable bonds have **negative convexity**.
- **Duration is NOT static:** Duration shrinks as yields rise and expands as yields fall. Relying on a fixed duration number during a 300 bps rate shock (like 2022–2023) caused Silicon Valley Bank to misjudge its held-to-maturity bond losses catastrophically.

---

## Concept 4: The Yield Curve as a Crystal Ball, Credit Spreads & Breakeven Inflation

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Plot the yield of 3-month, 2-year, 5-year, 10-year, and 30-year government bonds on one chart. That line is the **Yield Curve** — the smartest macro forecasting machine on the planet.
- **Normal (Upward-Sloping):** Long-term bonds pay more than short-term bonds to compensate for inflation and time risk. Banks borrow short (deposits) and lend long (mortgages) profitably.
- **Inverted (`10Y < 2Y`):** Short-term rates are higher than long-term rates because the central bank has hiked policy rates aggressively while the bond market predicts a **recession** that will force steep rate cuts ahead. Inverted curves have preceded almost every modern US recession by 6–18 months!

Even more actionable than the static shape is *how* the curve moves across four institutional regimes:
1. **Bull Steepener:** Yields fall, `2Y` falls faster than `10Y` (central bank slashing rates -> recession trough / early recovery).
2. **Bear Steepener:** Yields rise, `10Y` rises faster than `2Y` (reflation, hot growth, or sovereign fiscal deficit fears -> commodities & financials).
3. **Bull Flattener:** Yields fall, `10Y` falls faster than `2Y` (disinflation / growth scare -> long-duration bonds & growth stocks rally).
4. **Bear Flattener:** Yields rise, `2Y` rises faster than `10Y` (central bank hiking aggressively -> late-cycle squeeze on cyclicals).

Next, compare a corporate bond to a same-maturity sovereign bond. That extra yield is the **Credit Spread** (`YTM_corp - YTM_gsec`). Because bondholders have capped upside and total-loss downside, credit traders are paranoid. **Credit spreads almost always widen BEFORE equity markets crash** — making BBB/High-Yield spreads an essential early-warning radar for stock traders.

Finally, **Inflation-Linked Bonds** (US TIPS, Indian IIBs) adjust principal for CPI, so their quoted yield is a direct market **real yield**. Subtracting the TIPS yield from the nominal Treasury yield gives **Breakeven Inflation** — the market's real-time inflation forecast.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. Yield Curve Slope (2s10s):
   Slope_2s10s = y_10Y - y_2Y

2. Four Yield-Curve Regime Shifts:
   Delta_y_10Y < 0 and Delta_Slope > 0  --> Bull Steepener (Cuts priced in)
   Delta_y_10Y > 0 and Delta_Slope > 0  --> Bear Steepener (Inflation / Fiscal surge)
   Delta_y_10Y < 0 and Delta_Slope < 0  --> Bull Flattener (Disinflation / Slowdown)
   Delta_y_10Y > 0 and Delta_Slope < 0  --> Bear Flattener (Hawkish central bank hikes)

3. Credit Spread & Spread-Duration Loss:
   Credit_Spread = y_corp - y_gsec
   %Delta_P_credit ≈ -ModDur * Delta_Spread

4. Breakeven Inflation (Exact & Approx):
   BEI_exact  = ((1 + y_nominal) / (1 + y_real)) - 1
   BEI_approx = y_nominal - y_real
```

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def classify_curve_shift(d2y: Decimal, d10y: Decimal) -> str:
    d_slope = d10y - d2y
    if d10y < Decimal("0") and d_slope > Decimal("0"):
        return "Bull Steepener (Aggressive Rate Cuts)"
    if d10y > Decimal("0") and d_slope > Decimal("0"):
        return "Bear Steepener (Reflation / Fiscal Stress)"
    if d10y < Decimal("0") and d_slope < Decimal("0"):
        return "Bull Flattener (Disinflation / Growth Scare)"
    return "Bear Flattener (Central Bank Tightening)"

print("Curve Shift (+45bp 2Y, +15bp 10Y):", classify_curve_shift(Decimal("0.45"), Decimal("0.15")))
print("Curve Shift (-60bp 2Y, -20bp 10Y):", classify_curve_shift(Decimal("-0.60"), Decimal("-0.20")))

# Credit Spread Widening Shock: 5Y BBB Corp (ModDur = 4.0) widens +150 bps
gsec_5y, bbb_5y = Decimal("0.0700"), Decimal("0.0925")
spread_0 = (bbb_5y - gsec_5y) * Decimal("10000")
spread_shock = Decimal("0.0150")
credit_loss_pct = -Decimal("4.0") * spread_shock * Decimal("100")

# Breakeven Inflation (10Y US Nominal = 4.30%, 10Y TIPS Real = 1.90%)
bei_exact = (((Decimal("1.0430")) / Decimal("1.0190")) - Decimal("1")) * Decimal("100")

print(f"5Y BBB Initial Spread : {q2(spread_0)} bps | +150 bps Widening P&L: {q2(credit_loss_pct)}%")
print(f"10Y Breakeven Infl.   : {q2(bei_exact)}% (approx 2.40%)")
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **The "Un-Inversion" Recession Trap:** Retail traders breathe a sigh of relief when an inverted yield curve turns positive again. Historically, the recession usually begins *after* the curve **bull-steepens back into positive territory** as the central bank panics and slashes short-term rates!
- **Rating Migration Cliff ("Fallen Angels"):** Pension funds and insurance mandates often forbid holding bonds below Investment Grade (`BBB-`). When a `BBB-` corporate bond is downgraded one notch to `BB+` (High Yield), forced institutional selling causes credit spreads to gap wider far beyond pure default math.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close the chapter and explain these four insights aloud without notes:

1. **The Seesaw Proof:** Why does a 10-year zero-coupon bond swing roughly 30–40% harder for a 100 bps rate move than a 10-year 8% coupon bond of the exact same maturity?
2. **The Convexity Airbag:** Sketch the Price-vs-Yield curve and explain why positive convexity makes equal upside/downside yield bets asymmetric in your favor.
3. **Bear Steepener vs Bull Steepener:** Both make the `2s10s` slope steeper, yet they signal opposite macro worlds. Explain what moves in each and which equity sectors win.
4. **The Credit Canary:** Why do BBB/High-Yield credit spreads typically widen months *before* the Nifty 50 or S&P 500 rolls over?

### Causal Transmission Diagram

```text
  [RBI / Fed Policy] ---> [2Y Yield (Policy Anchor)]
                                     \
                                      +---> [2s10s Curve Slope & Regime]
                                     /                |
  [Growth + Infl + Deficit] -> [10Y Yield]            v
                                  |         [Inverted -> Bull Steepener]
                                  v                   |
                     [Credit Spreads (BBB - G-Sec)]   v
                                  |         [Recession / Early-Cycle Signal]
                                  v
                     [Equity Risk Appetite & P/E Gravity]
```

---

## Tantra Verification Lab

### Lab Goal

Build a production-grade pure-`Decimal` **Fixed-Income Risk & Total-Return Engine** that computes price, YTM (via bisection), Macaulay Duration, Modified Duration, DV01, and Convexity, and then compares the quarterly return distribution of a **10-Year G-Sec** vs a **2-Year T-Note** across a volatile yield path using `tantra.quant.{returns, mean, std_dev}`.

### Verified Python Code

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns, mean, std_dev
from tantra_examples import SampleInstruments, synthetic_bars  # Verified Tantra backtest primitives

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def bond_metrics(fv: Decimal, coupon_rate: Decimal, ytm: Decimal, years: int) -> dict[str, Decimal]:
    c = fv * coupon_rate
    p = Decimal("0")
    mac_num = Decimal("0")
    conv_num = Decimal("0")
    for t in range(1, years + 1):
        cf = c + (fv if t == years else Decimal("0"))
        pv = cf / ((Decimal("1") + ytm) ** t)
        p += pv
        mac_num += Decimal(t) * pv
        conv_num += Decimal(t * (t + 1)) * pv
    mac = mac_num / p
    mod = mac / (Decimal("1") + ytm)
    dv01 = mod * p * Decimal("0.0001")
    conv = conv_num / (p * ((Decimal("1") + ytm) ** 2))
    return {"price": p, "mac_dur": mac, "mod_dur": mod, "dv01": dv01, "convexity": conv}

# Verify exact 3Y 8% bond @ 10% YTM
m3 = bond_metrics(Decimal("1000"), Decimal("0.08"), Decimal("0.10"), 3)
print(
    f"3Y 8% @ 10% | P=INR {q2(m3['price'])} | ModDur={q2(m3['mod_dur'])} | "
    f"DV01=INR {q2(m3['dv01'])} | Conv={q2(m3['convexity'])}"
)

# Compare 2Y vs 10Y 7% Sovereign Bonds across a 4-quarter yield cycle (7.0% -> 7.8% -> 7.5% -> 6.8% -> 6.2%)
yield_path = [Decimal("0.070"), Decimal("0.078"), Decimal("0.075"), Decimal("0.068"), Decimal("0.062")]

p_2y = [bond_metrics(Decimal("1000"), Decimal("0.07"), y, 2)["price"] for y in yield_path]
p_10y = [bond_metrics(Decimal("1000"), Decimal("0.07"), y, 10)["price"] for y in yield_path]

r_2y = returns(p_2y)
r_10y = returns(p_10y)

for label, prices, rets in [("2Y Sovereign (Low Dur)", p_2y, r_2y), ("10Y Sovereign (High Dur)", p_10y, r_10y)]:
    tot = ((prices[-1] - prices[0]) / prices[0]) * Decimal("100")
    avg = mean(rets) * Decimal("100")
    vol = std_dev(rets) * Decimal("100")
    print(f"{label:<24} | Price Move: {q2(tot):+6.2f}% | Mean/Qtr: {q2(avg):+5.2f}% | Vol/Qtr: {q2(vol):5.2f}%")
```

### Expected Output

```text
3Y 8% @ 10% | P=INR 950.26 | ModDur=2.52 | DV01=INR 0.24 | Conv=8.94
2Y Sovereign (Low Dur)   | Price Move:  +1.47% | Mean/Qtr: +0.37% | Vol/Qtr:  1.26%
10Y Sovereign (High Dur) | Price Move:  +5.83% | Mean/Qtr: +1.55% | Vol/Qtr:  5.45%
```

*(Note: Price-only mark-to-market excludes quarterly coupon carry; adding `+1.75%/qtr` coupon carry lifts total return while preserving the exact duration volatility ratio of ~4.3x between 10Y and 2Y bonds.)*

### Perturbation Challenge

1. **Zero-Coupon Comparison:** Set `coupon_rate = Decimal("0.00")` on the 10-year bond and re-run. Verify that `MacDur` equals exactly `10.00` years and observe how much both `Vol/Qtr` and `Convexity` jump!
2. **DV01 Neutral Hedge:** How much Face Value of the 2-year bond must you short to neutralize the DV01 of an `INR 10 Crore` long position in the 10-year bond at `y = 7.0%`? Compute the exact hedge ratio (`DV01_10Y / DV01_2Y`).

### Hand-in Checklist

- [ ] All bond valuation and sensitivity routines run in exact `Decimal` with zero floats.
- [ ] Verified `3Y 8% @ 10%` outputs match `P = 950.26`, `ModDur = 2.52`, `DV01 = 0.24`, `Conv = 8.94`.
- [ ] Completed the Zero-Coupon and DV01-neutral hedge ratio perturbations.

---

## Practice Problems

1. **Bond Pricing & Accrued Interest:** A 2-year Indian G-Sec (`FV = INR 1,000`, `7.00%` semi-annual coupon) trades at a `7.00%` YTM. You buy it `90` days after the previous coupon date (180-day period). What are the Clean Price, Accrued Interest, and Dirty Price?
2. **Implied Forward Rate:** The 1-year zero-coupon G-Sec yields `6.00%` and the 2-year zero-coupon G-Sec yields `6.60%`. Calculate the exact implied 1-year forward rate starting 1 year from now (`f_{1,2}`).
3. **DV01 Portfolio Risk:** A bond fund holds `INR 50 Crore` market value of 10-year G-Secs with a Modified Duration of `6.80`. Calculate the fund's exact rupee DV01 (loss/gain for a 1 bp yield move) and approximate P&L if yields jump `+35 bps`.
4. **Duration + Convexity Asymmetry:** A bond has `ModDur = 7.50` and `Convexity = 72.0`. Estimate the `%ΔP` for a `+100 bps` yield hike and a `-100 bps` yield drop. How many basis points of gain does convexity add in *each* scenario?
5. **Breakeven Inflation & Credit Spread:** A 10-year nominal US Treasury yields `4.50%`, a 10-year TIPS yields `2.00%`, and a 10-year BBB corporate bond yields `6.10%`. Compute the exact Breakeven Inflation rate and the BBB Credit Spread in basis points.

### Solutions

1. Since `YTM == Coupon (7.00%)`, Clean Price = `INR 1,000.00` (Par). Semi-annual coupon = `INR 35.00`. Accrued Interest = `35.00 * (90 / 180) = INR 17.50`. Dirty Price = `INR 1,017.50`.
2. `f_{1,2} = (1.066^2 / 1.060) - 1 = (1.136356 / 1.060) - 1 = +7.2034%` (`7.20%`).
3. `DV01 = 6.80 * 50,00,00,000 * 0.0001 = INR 3,40,000` (`INR 3.40 Lakh` per bp). For `+35 bps`, approximate loss = `-35 * 3.40 Lakh = -INR 1.19 Crore`.
4. Convexity adjustment = `+0.5 * 72.0 * (0.01)^2 = +0.0036` (`+36 bps` in BOTH directions!). For `+100 bps`: `-7.50% + 0.36% = -7.14%`. For `-100 bps`: `+7.50% + 0.36% = +7.86%`.
5. Exact `BEI = (1.045 / 1.020) - 1 = +2.45%`. BBB Credit Spread = `(6.10% - 4.50%) * 10,000 = 160 bps`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. A bond with a `7%` coupon trading at a `9%` YTM trades at: | Par | A Premium | A Discount | Zero value | **C** |
| 2. What is the **Dirty Price** of a bond? | Clean Price minus Accrued Interest | Clean Price plus Accrued Interest | Face Value minus Coupon | Market Price of a junk bond | **B** |
| 3. Which bond has the **highest** Macaulay Duration (assuming equal 10-year maturity)? | 10% coupon bond | 7% coupon bond | 4% coupon bond | Zero-coupon bond | **D** |
| 4. Positive **Convexity** implies that for equal-sized yield moves, a bond's price: | Rises MORE when yields fall than it drops when yields rise | Drops MORE when yields rise than it gains when yields fall | Moves strictly linearly with yields | Never changes | **A** |
| 5. When 2Y yields plunge `-60 bps` while 10Y yields fall `-20 bps`, the curve shift is a: | Bear Flattener | Bull Flattener | Bear Steepener | Bull Steepener | **D** |
| 6. Why do institutional equity strategists watch BBB/High-Yield credit spreads closely? | Credit spreads are lagging indicators | Credit spreads typically widen BEFORE equity crashes | Credit spreads equal Breakeven Inflation | Credit spreads never change | **B** |
| 7. Subtracting the 10Y TIPS real yield from the 10Y nominal Treasury yield measures: | Credit Spread | Term Premium | Breakeven Inflation | Macaulay Duration | **C** |

---

## Glossary

- **Accrued Interest:** The pro-rata coupon interest earned since the last coupon payment date, owed by the bond buyer to the seller at settlement.
- **Breakeven Inflation (BEI):** The inflation rate implied by the spread between a nominal sovereign bond and a same-maturity inflation-linked bond (TIPS/IIB).
- **Clean Price vs Dirty Price:** Clean price is the quoted price excluding accrued interest; Dirty (invoice) price is Clean Price plus Accrued Interest.
- **Convexity:** The second-order curvature of a bond's price-yield function; positive convexity cushions losses when yields rise and amplifies gains when yields fall.
- **Credit Spread:** The yield premium (`YTM_corporate - YTM_sovereign`) compensating investors for default, liquidity, and downgrade risk.
- **DV01 (PVBP):** Dollar/Rupee Value of a 1 Basis Point (`0.01%`) parallel shift in yield: `ModDur * Price * 0.0001`.
- **Implied Forward Rate:** The future interest rate locked in today by the no-arbitrage relationship between two maturities on the zero-coupon spot curve.
- **Macaulay Duration:** The present-value-weighted average time (in years) to receive a bond's cash flows.
- **Modified Duration:** First-order linear sensitivity of bond price to yield changes (`MacDur / (1 + y/m)`).
- **Yield to Maturity (YTM):** The internal rate of return (IRR) equating the present value of all scheduled coupons and face value to the bond's current market price.

**Next:** [2.4 — Cross-Asset Intermarket Transmission & The Four Macro Regimes](04-cross-asset-regimes.md)
