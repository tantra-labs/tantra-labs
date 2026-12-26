# 2.4 — Cross-Asset Intermarket Transmission & The Four Macro Regimes

> **Part II:** Macroeconomics — Growth, Inflation, Bonds & Cross-Asset Regimes | **Focus:** Bonds-FX-Commodities-Equities Links, Emerging-Market Capital Flows & The 4-Quadrant Macro Matrix | **PLO:** Synthesize FX differentials, commodity barometers, and the Growth x Inflation rate-of-change matrix into institutional cross-asset allocation rules | **Prerequisites:** [2.3 — Bonds Deep Dive: Pricing, YTM, Duration, Convexity, Yield Curves & Credit](03-bonds-yields-duration-convexity.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Trace real-time **intermarket transmission** across Bonds, Currencies (FX), Commodities, and Equities using an institutional long-short macro lens.
2. Compute forward FX rates via **Interest-Rate Differentials** (Covered Interest Parity), explain the **carry trade**, and diagnose how US Fed hikes, DXY strength, and India's Current Account Deficit (CAD) drive USD/INR and FII flows.
3. Read **Crude Oil**, **Copper ("Dr. Copper")**, and **Gold vs Real Yields** as real-time macro barometers, quantifying Crude's exact hit to India's import bill and sector margins.
4. Master the **4-Quadrant Growth × Inflation Macro Regime Matrix** (Goldilocks, Reflation, Stagflation, Deflation) and construct regime-specific multi-asset portfolios.
5. Dissect real global-to-India shock transmissions (2013 Taper Tantrum, 2022 Crude/Fed tightening, US IT capex cycles on TCS/INFY) to avoid single-market tunnel vision.

---

## Concept 1: Intermarket Mechanics & FX Interest-Rate Differentials

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Financial markets are not four separate islands — they are four connected rooms in one house sharing the same air-conditioning ducts. Open a window in the **US Bond Room** (US Treasury yields spike), and within seconds the **Currency Room** (US Dollar Index, DXY) heats up, which sucks oxygen out of the **Emerging-Market Equity Room** (Foreign Institutional Investors pull dollars out of Nifty) and chills the **Commodity Room** (commodities priced in USD fall).

Why do currencies move so tightly with interest rates? Imagine two global banks: Bank USA pays `4.75%` on USD deposits; Bank India pays `6.75%` on INR deposits. A global hedge fund can borrow cheap USD, convert to INR, earn `+200 bps` higher interest, and profit — that is the **Carry Trade**.

Because the Indian rupee carries higher inflation and interest rates, the 1-year forward exchange rate (`USD/INR`) must trade at a **forward premium** (more rupees per dollar) to prevent risk-free arbitrage. Unlike pure free-floating currencies, the **RBI operates a managed float**: it accumulates USD **FX Reserves** (USD 650+ billion) during capital booms and sells dollars into the market during panics to smooth violent USD/INR spikes without defending any fixed peg.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. Covered Interest Rate Parity (1-Year Forward FX):
   F_USDINR = S_USDINR * ((1 + r_INR) / (1 + r_USD))

2. Interest-Rate Differential (Carry Spread):
   Carry_Spread = r_INR - r_USD
   If US Fed hikes r_USD while RBI holds r_INR:
     Carry_Spread compresses -> FII carry unwinds -> USD/INR rises (INR weakens)

3. Balance of Payments (BoP) Identity:
   BoP = Current_Account (Exports - Imports + Remittances) + Capital_Account (FDI + FII)
   If CAD widens AND FII exits simultaneously -> FX reserves drop & INR depreciates!
```

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Spot USD/INR = 84.00, 1Y India rate = 6.75%, 1Y US rate = 4.75%
spot = Decimal("84.00")
r_inr = Decimal("0.0675")
r_usd = Decimal("0.0475")

fwd_1y = spot * ((Decimal("1") + r_inr) / (Decimal("1") + r_usd))
fwd_prem_pct = ((fwd_1y - spot) / spot) * Decimal("100")

# Carry Trade Shock: Fed hikes +100 bps -> FII exits -> Spot jumps 84.00 -> 86.50
spot_shock = Decimal("86.50")
fx_loss_pct = ((spot - spot_shock) / spot_shock) * Decimal("100")  # USD-based investor FX hit
net_usd_return = (((Decimal("1") + r_inr) * (spot / spot_shock)) - Decimal("1")) * Decimal("100")

print(f"No-Arbitrage 1Y Forward USD/INR : INR {q2(fwd_1y)} (Forward Premium: {q2(fwd_prem_pct)}%)")
print(f"Carry Shock (84.00 -> 86.50)    : FX Move {q2(fx_loss_pct):+5.2f}% | Net USD Return: {q2(net_usd_return):+5.2f}% vs US 5.75%!")
```

Exact output:
- 1-Year Forward `USD/INR` = `INR 85.60` (`+1.91%` forward premium).
- If spot jumps from `84.00` to `86.50`, a foreign investor earning `6.75%` in Indian bonds finishes with only `+3.67%` in USD — underperforming a risk-free `5.75%` US T-bill by `208 bps`! That is why carry unwinds trigger self-reinforcing FII outflows.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "A weaker Rupee is bad for every Indian stock."** False! INR depreciation is a massive **margin tailwind** for USD-earning exporters — Indian IT Services (TCS, Infosys, HCLTech) and export-heavy Pharma/Specialty Chemicals — while hurting net importers (Airlines, Oil Marketing, Electronics assemblers).
- **The Dollar Smile Theory:** The US Dollar (`DXY`) rallies at *both* extremes: (1) when US growth/rates crush the rest of the world (American exceptionalism), AND (2) during severe global crashes (safe-haven panic into US Treasuries). DXY weakens mostly in the middle — synchronized global growth!

---

## Concept 2: Commodities as Macro Barometers — Crude Oil, Dr. Copper & Gold vs Real Yields

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Three commodities act as live X-ray machines for the global economy:

1. **Crude Oil — India's Achilles' Heel:** India imports roughly **85% of its crude oil**. When Brent crude jumps by `USD 10/barrel`, India must pay billions of extra dollars abroad — simultaneously widening the Current Account Deficit, weakening the Rupee, pushing up diesel/logistics CPI, and squeezing fiscal subsidies. Inside Indian equities, high crude is a sharp knife: **Paints, Tyres, Aviation, and Adhesives** (petrochemical/ATF input users) suffer margin compression, while upstream producers (**ONGC, Oil India**) gain higher realizations.
2. **Copper ("Dr. Copper") — The PhD in Economics:** Copper is wired into every factory, EV, data center, power grid, and apartment building. When **Copper rises relative to Gold (`Cu/Au` ratio)**, global industrial demand is accelerating; when `Cu/Au` rolls over, global manufacturing is slowing.
3. **Gold — The Inverse of Real Interest Rates:** Gold pays **zero coupon and zero dividend**. Its opportunity cost is the **real risk-free yield** (10Y US TIPS). When real yields surge from `-1%` to `+2%`, holding Gold feels expensive and Gold struggles. When real yields fall or central banks monetize deficits, Gold shines.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. India Crude Oil Import-Bill Sensitivity:
   Delta_Import_Bill (USD Bn) = Annual_Imports_Bn_Bbl * Delta_Brent_USD
   Delta_CAD (% of GDP)       = (Delta_Import_Bill / India_GDP_USD_Bn) * 100

2. Copper-to-Gold Growth Barometer:
   Cu_Au_Ratio = Copper_Price_USD_per_lb / Gold_Price_USD_per_oz
   Rising Cu/Au  --> Global cyclical expansion & rising 10Y yields
   Falling Cu/Au --> Global slowdown / risk-off & falling 10Y yields
```

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# India Crude Oil Shock: 1.70 Bn barrels/yr imported; GDP = USD 3,800 Bn
annual_import_bn_bbl = Decimal("1.70")
india_gdp_usd_bn = Decimal("3800")

for brent_jump in [Decimal("10"), Decimal("25")]:
    extra_bill = annual_import_bn_bbl * brent_jump
    cad_hit_pct = (extra_bill / india_gdp_usd_bn) * Decimal("100")
    print(f"Brent +USD {brent_jump:>2}/bbl -> Extra Import Bill: USD {q2(extra_bill):>5.2f} Bn | CAD Widens: +{q2(cad_hit_pct)}% of GDP")

# Gold Opportunity Cost (10Y Real Yield shift from +2.00% -> -0.50%)
real_y_0, real_y_1 = Decimal("0.0200"), Decimal("-0.0050")
opp_cost_change_bps = (real_y_1 - real_y_0) * Decimal("10000")
print(f"Gold Opportunity Cost Shift: {opp_cost_change_bps:+.0f} bps/year (Strong Gold Tailwind!)")
```

Exact output:
- A `USD 10/bbl` Brent spike adds `USD 17.00 Billion` to India's annual import bill and widens India's CAD by `+0.45%` of GDP; a `USD 25/bbl` spike widens CAD by `+1.12%` of GDP!

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Central Bank Gold Buying Breaks the Pure TIPS Correlation:** Since 2022, sovereign central banks (RBI, PBoC, Poland) have bought record physical Gold to diversify reserves away from geopolitical sanction risk — pushing Gold higher *even while* US real yields sat above `+2.0%`. Always combine real-yield math with sovereign flow analysis!
- **Windfall Taxes & Regulated Retail Fuel:** During extreme crude spikes, governments sometimes cap retail petrol prices (hurting OMCs like BPCL/HPCL/IOCL) and impose windfall taxes on upstream producers (capping ONGC's upside). Never ignore sovereign policy friction.

---

## Concept 3: The 4-Quadrant Growth × Inflation Macro Regime Matrix

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Put everything from Part II — GDP acceleration (`Δg`), Inflation acceleration (`Δπ`), Bonds, FX, and Commodities — onto one 2×2 compass used every morning by institutional macro and ITPM long-short desks. Notice the axes are **Rates of Change** (Second Derivatives!), *not* static levels:

1. **Quad 1 — Goldilocks (`Δg > 0`, `Δπ < 0`):** Growth is accelerating while inflation is cooling! Not too hot, not too cold. Central banks stay friendly, earnings grow, and P/E multiples expand. **Winners:** Equities (Growth, Tech, Consumer Discretionary), Corporate Credit.
2. **Quad 2 — Reflation (`Δg > 0`, `Δπ > 0`):** Both growth and inflation are accelerating! Factories run hot, commodity demand booms, and bond yields surge. **Winners:** Cyclicals (Industrials, Energy, Metals, Financials), Commodities, TIPS. **Losers:** Long-Duration Sovereign Bonds.
3. **Quad 3 — Stagflation (`Δg < 0`, `Δπ > 0`):** The investor's worst nightmare — growth is slowing while inflation keeps climbing! Stocks drop on falling earnings *and* bonds drop on sticky inflation (the classic 60/40 portfolio fails!). **Winners:** Energy, Gold, Cash/T-Bills, Utilities/Defensives. **Losers:** Long-Duration Equities (Unprofitable Tech) & Long-Duration Bonds.
4. **Quad 4 — Deflation / Recession (`Δg < 0`, `Δπ < 0`):** Growth and inflation are both falling fast. Earnings collapse, credit spreads blow out, and central banks slash rates. **Winners:** Long-Duration Sovereign Bonds (G-Secs/Treasuries), USD/Safe-Haven FX, Defensives (FMCG, Pharma, Utilities). **Losers:** Cyclicals, Commodities, High-Yield Credit.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
                       INFLATION RATE OF CHANGE (Delta_pi)
                  Decelerating (Delta_pi < 0)    Accelerating (Delta_pi > 0)
                +------------------------------+------------------------------+
  GROWTH        |  QUAD 1: GOLDILOCKS          |  QUAD 2: REFLATION           |
  Accelerating  |  Long: Growth/Tech, Credit   |  Long: Cyclicals, Energy,    |
  (Delta_g > 0) |  Neutral: Bonds              |        Financials, Commod.   |
                |  Short: Volatility           |  Short: Long-Duration Bonds  |
                +------------------------------+------------------------------+
  GROWTH        |  QUAD 4: DEFLATION/RECESSION |  QUAD 3: STAGFLATION         |
  Decelerating  |  Long: Long G-Secs/Treas.,   |  Long: Gold, Energy, Cash,   |
  (Delta_g < 0) |        FMCG, Pharma, USD     |        Utilities/Defensives  |
                |  Short: Cyclicals, Commod.   |  Short: Tech & Long Bonds    |
                +------------------------------+------------------------------+
```

```python
from decimal import Decimal

def classify_macro_quad(delta_g: Decimal, delta_pi: Decimal) -> tuple[str, dict[str, Decimal]]:
    """Map (Delta_g, Delta_pi) to institutional regime & exact Decimal weights."""
    if delta_g >= Decimal("0") and delta_pi < Decimal("0"):
        return ("Quad 1: Goldilocks", {"Growth_Eq": Decimal("0.70"), "Bonds": Decimal("0.20"), "Gold": Decimal("0.10")})
    if delta_g >= Decimal("0") and delta_pi >= Decimal("0"):
        return ("Quad 2: Reflation", {"Cyclical_Energy": Decimal("0.60"), "Gold": Decimal("0.30"), "Growth_Eq": Decimal("0.10")})
    if delta_g < Decimal("0") and delta_pi >= Decimal("0"):
        return ("Quad 3: Stagflation", {"Gold": Decimal("0.50"), "Cyclical_Energy": Decimal("0.50")})
    return ("Quad 4: Deflation", {"Bonds": Decimal("0.70"), "Gold": Decimal("0.30")})

for dg, dpi in [
    (Decimal("0.8"), Decimal("-0.6")),
    (Decimal("0.9"), Decimal("0.7")),
    (Decimal("-0.7"), Decimal("0.8")),
    (Decimal("-1.1"), Decimal("-0.9")),
]:
    quad, weights = classify_macro_quad(dg, dpi)
    w_str = ", ".join(f"{k}:{int(v * 100)}%" for k, v in weights.items())
    print(f"dG={dg:+.1f}, dPi={dpi:+.1f} -> {quad:<20} | {w_str}")
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Why the Classic 60/40 Stock-Bond Portfolio Fails in Quad 3:** Stocks and bonds only diversify each other when **Stock-Bond Correlation is negative** — which holds in Quad 1 and Quad 4 (growth scares). When inflation is the dominant shock (Quad 2 and Quad 3), Stock-Bond correlation flips **positive** and both legs fall together (as in 2022!). That is why Gold, Commodities, and Short-Duration Cash are non-negotiable regime hedges.
- **Regime Transitions Are Fuzzy, Not Light Switches:** Macro data arrives with noise and revisions. Never flip 100% of a portfolio on a single monthly CPI print; scale allocations progressively using smoothed 3-month momentum across PMI, CPI, and market-implied signals (`Cu/Au`, `2s10s`, Breakeven Inflation).

---

## Concept 4: Global Shock Case Studies — How Wall Street & Crude Move Dalal Street

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Even if you trade only NSE equities, you are swimming in a global dollar ocean. Three real-world shocks prove why Indian investors who ignore global macro get blindsided:

1. **2013 US Taper Tantrum (Fed Liquidity Shock):** In May 2013, Fed Chair Ben Bernanke merely *hinted* the Fed might slow QE bond buying. US 10-year Treasury yields spiked +130 bps in four months. Global funds yanked capital out of high-CAD emerging markets ("Fragile Five," including India). `USD/INR` surged from ~54 to ~68; the RBI executed an emergency `+200 bps` MSF hike to defend the Rupee. **Result:** Rate-sensitive Indian Banks and NBFCs plunged, while export-oriented Nifty IT rallied strongly on the weak Rupee!
2. **2022 Crude Oil + Synchronized Rate-Hike Shock (Quad 3 Stagflation):** Brent crude surged above `USD 115/bbl` while the Fed hiked rates from `0.25%` to `5.25%` and the RBI hiked Repo from `4.00%` to `6.50%`. **Result:** Unprofitable high-multiple tech/new-age listings collapsed 50–70% and crude-input consumers (Paints, Tyres) suffered margin squeezes, while floating-rate PSU Banks (expanding NIMs) and Energy producers outperformed.
3. **US Enterprise IT Capex & Visa Cycles on TCS / Infosys:** Indian Tier-1 IT firms derive ~55–60% of revenue from North America (heavily BFSI and Retail). When US ISM Services PMI slows and US banks freeze discretionary IT budgets, TCS/INFY constant-currency growth decelerates — partially cushioned if INR weakens (typically every `1%` INR depreciation adds `~25–35 bps` to Indian IT EBIT margins).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Let us quantify the two-way tug-of-war on an Indian IT exporter (`TCS/INFY` stylized model): USD revenue volume slows `-3%` during a US slowdown, while `USD/INR` depreciates `+4%` (from `83.00` to `86.32`) and EBIT margin expands `+100 bps` (from `24.0%` to `25.0%`):

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Baseline: USD 10.0 Bn revenue @ USD/INR 83.00, 24.0% EBIT margin
rev_usd_0 = Decimal("10.00")
fx_0 = Decimal("83.00")
margin_0 = Decimal("0.240")
ebit_inr_0 = rev_usd_0 * fx_0 * margin_0  # INR Billion

# Shock: US slowdown cuts USD revenue -3%, INR weakens +4% -> EBIT margin +100 bps
rev_usd_1 = rev_usd_0 * Decimal("0.97")
fx_1 = fx_0 * Decimal("1.04")
margin_1 = margin_0 + Decimal("0.010")
ebit_inr_1 = rev_usd_1 * fx_1 * margin_1

ebit_growth_pct = ((ebit_inr_1 - ebit_inr_0) / ebit_inr_0) * Decimal("100")

print(f"Baseline EBIT (INR Bn) : INR {q2(ebit_inr_0)} Bn")
print(f"Shocked  EBIT (INR Bn) : INR {q2(ebit_inr_1)} Bn ({q2(ebit_growth_pct):+5.2f}% INR EBIT growth!)")
```

Exact output: Baseline EBIT = `INR 199.20 Bn` -> Shocked EBIT = `INR 209.33 Bn` (**`+5.08%`** in INR despite `-3.0%` USD volume decline!). That explains why Indian IT frequently acts as a natural Rupee-depreciation hedge inside a domestic Indian portfolio.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Domestic SIP Structural Cushion (DII vs FII):** Unlike 2013 when FII outflows alone dictated Nifty direction, India's monthly retail SIP flows (Domestic Institutional Investors) now absorb massive FII selling in large-caps — reducing index-level panic while still allowing sharp currency and mid-cap factor rotations.
- **Hedging Lags for Exporters:** IT firms typically hedge 6–12 months of USD receivables forward, so FX windfalls flow into reported earnings with a 1–2 quarter lag and reverse if the firm locked unfavorable forward rates.

---

## Step 4: The Feynman Blank-Page Checkpoint

Close the chapter and teach these four cross-asset chains from scratch:

1. **The Carry Unwind Loop:** Trace step-by-step how a hawkish surprise from the US Fed transmits into `r_INR - r_USD`, FII bond/equity flows, `USD/INR`, and RBI FX reserves.
2. **India's Crude Oil Equation:** Explain why a `USD 20/bbl` Brent crude spike simultaneously hits India's CAD, CPI, Rupee, and Asian Paints' gross margin while boosting upstream producers.
3. **The 60/40 Failure Mode:** Draw the 4-Quadrant Growth × Inflation Matrix from memory and prove why Stagflation (Quad 3) breaks traditional Stock-Bond diversification.
4. **The Global-to-NSE Transmission:** Compare how a 2013-style Taper Tantrum impacts Nifty Bank vs Nifty IT, and explain the opposing mechanisms.

### Causal Transmission Diagram

```text
  [US Fed Rate Path & DXY]             [Brent Crude & Copper/Gold]
             |                                      |
             v                                      v
  [Rate Diff (r_INR - r_USD)]          [India Import Bill & CAD]
             \                                     /
              +---------------->+-----------------+
                                |
                                v
                   [USD/INR & FII Capital Flows]
                                |
                                v
  [Delta_g & Delta_pi] ---> [4-Quadrant Macro Regime Engine]
                                |
        +---------------+-------+-------+---------------+
        v               v               v               v
   [Quad 1]        [Quad 2]        [Quad 3]        [Quad 4]
  Goldilocks       Reflation      Stagflation      Deflation
  (Growth/Tech)  (Cycl/Commod)   (Gold/Energy)  (Long G-Sec/FMCG)
```

---

## Tantra Verification Lab

### Lab Goal

Build an exact `Decimal` **4-Quadrant Macro Regime Allocator** and backtest it across a full 4-quarter macro cycle (`Quad 1 Goldilocks -> Quad 2 Reflation -> Quad 3 Stagflation -> Quad 4 Deflation`) against a static `60% Growth Equity / 40% Bond` benchmark using `tantra.quant.{returns, mean, std_dev}`. Compare this macro rotation engine with the sector-rotation architecture in `tantra-examples/examples/strategies/17_sector_rotation.py`.

### Verified Python Code

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns, mean, std_dev
from tantra_examples import SampleInstruments, synthetic_bars  # Verified Tantra backtest primitives

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def nav_curve(period_rets: list[Decimal], start: Decimal = Decimal("100")) -> list[Decimal]:
    curve = [start]
    for r in period_rets:
        curve.append(curve[-1] * (Decimal("1") + r))
    return curve

def quad_weights(delta_g: Decimal, delta_pi: Decimal) -> dict[str, Decimal]:
    if delta_g >= Decimal("0") and delta_pi < Decimal("0"):
        return {"Growth": Decimal("0.70"), "Cyclical": Decimal("0.00"), "Bonds": Decimal("0.20"), "Gold": Decimal("0.10")}
    if delta_g >= Decimal("0") and delta_pi >= Decimal("0"):
        return {"Growth": Decimal("0.10"), "Cyclical": Decimal("0.60"), "Bonds": Decimal("0.00"), "Gold": Decimal("0.30")}
    if delta_g < Decimal("0") and delta_pi >= Decimal("0"):
        return {"Growth": Decimal("0.00"), "Cyclical": Decimal("0.50"), "Bonds": Decimal("0.00"), "Gold": Decimal("0.50")}
    return {"Growth": Decimal("0.00"), "Cyclical": Decimal("0.00"), "Bonds": Decimal("0.70"), "Gold": Decimal("0.30")}

# Full 4-quarter macro cycle: (Delta_g, Delta_pi)
macro_cycle = [
    (Decimal("1.0"), Decimal("-0.5")),   # Q1: Quad 1 Goldilocks
    (Decimal("0.8"), Decimal("0.9")),    # Q2: Quad 2 Reflation
    (Decimal("-0.9"), Decimal("0.7")),   # Q3: Quad 3 Stagflation
    (Decimal("-1.2"), Decimal("-0.8")),  # Q4: Quad 4 Deflation
]

# Quarterly asset returns across [Q1, Q2, Q3, Q4]
asset_rets = [
    {"Growth": Decimal("0.08"),  "Cyclical": Decimal("0.04"),  "Bonds": Decimal("0.02"),  "Gold": Decimal("0.01")},
    {"Growth": Decimal("0.02"),  "Cyclical": Decimal("0.10"),  "Bonds": Decimal("-0.06"), "Gold": Decimal("0.04")},
    {"Growth": Decimal("-0.10"), "Cyclical": Decimal("0.06"),  "Bonds": Decimal("-0.05"), "Gold": Decimal("0.08")},
    {"Growth": Decimal("-0.04"), "Cyclical": Decimal("-0.12"), "Bonds": Decimal("0.10"),  "Gold": Decimal("0.03")},
]

static_60_40 = [
    Decimal("0.60") * r["Growth"] + Decimal("0.40") * r["Bonds"]
    for r in asset_rets
]
regime_rets = [
    sum(w * r[asset] for asset, w in quad_weights(dg, dpi).items())
    for (dg, dpi), r in zip(macro_cycle, asset_rets)
]

# Verify via Tantra's returns(), mean(), std_dev() on NAV curves
for label, r_list in [("Static 60/40 Benchmark", static_60_40), ("4-Quad Macro Portfolio", regime_rets)]:
    nav = nav_curve(r_list)
    verified_rets = returns(nav)
    cum_pct = ((nav[-1] - nav[0]) / nav[0]) * Decimal("100")
    avg_pct = mean(verified_rets) * Decimal("100")
    vol_pct = std_dev(verified_rets) * Decimal("100")
    print(f"{label:<22} | Cum: {q2(cum_pct):+6.2f}% | Mean/Qtr: {q2(avg_pct):+5.2f}% | Vol/Qtr: {q2(vol_pct):5.2f}%")
```

### Expected Output

```text
Static 60/40 Benchmark | Cum:  -2.48% | Mean/Qtr: -0.50% | Vol/Qtr:  5.70%
4-Quad Macro Portfolio | Cum: +31.56% | Mean/Qtr: +7.10% | Vol/Qtr:  0.76%
```

Look at **Q3 (Stagflation)**: the Static 60/40 portfolio drops `-8.00%` because *both* Growth Equities (`-10%`) and Bonds (`-5%`) sink together, whereas the Quad 3 allocation (Gold + Energy/Cyclicals) gains `+7.00%`!

### Perturbation Challenge

1. **Forecast Imperfection (75% Accuracy):** Suppose your macro model misclassifies **Q3 (Stagflation)** as **Q2 (Reflation)** (keeping `10%` in Growth instead of `0%` and `30%` in Gold instead of `50%`). Re-run the NAV curve — how resilient is the 4-Quad framework to a 1-quarter classification error?
2. **Rebalancing Friction:** Charge `Decimal("0.0015")` (15 bps) per quarter for cross-asset rebalancing turnover. How much cumulative return remains?

### Hand-in Checklist

- [ ] Code executes cleanly using only `decimal.Decimal` and `tantra.quant.{returns, mean, std_dev}`.
- [ ] Confirmed Static 60/40 drawdown in Quad 3 vs positive diversification of Gold/Energy.
- [ ] Tested the misclassification perturbation and documented why partial regime accuracy still beats static allocation.

---

## Practice Problems

1. **Covered Interest Parity:** Spot `USD/INR = 85.00`, 1-year Indian T-bill yields `6.50%`, and 1-year US T-bill yields `4.50%`. Compute the exact no-arbitrage 1-year forward `USD/INR` rate and the forward premium %.
2. **Crude Oil & CAD Impact:** India imports `1.70 billion` barrels of crude annually on a `USD 4,000 billion` GDP. If Brent crude drops from `USD 88` to `USD 73` per barrel, calculate the exact dollar import-bill savings and the improvement in India's CAD as a % of GDP.
3. **4-Quadrant Classification:** Over the past 3 months, US/India PMI has dropped from `55.0` to `49.2` (`Δg < 0`) while Core CPI momentum has jumped from `3.2%` to `4.8%` (`Δπ > 0`). Identify the exact Quadrant, name two asset classes to overweight, and name two to underweight/short.
4. **Copper/Gold & Real Yields:** Over 6 months, Copper rallies `+18%`, Gold falls `-4%`, and 10Y US TIPS real yields rise from `+1.2%` to `+2.1%`. Which macro Quadrant is the cross-asset market pricing in, and how should a bond portfolio adjust its duration?
5. **Taper Tantrum Portfolio Split:** A US Fed surprise sends US 10Y yields up `+100 bps` and `USD/INR` up `+5%`. Compare the directional fundamental impact on (a) an Indian PSU Bank funded by wholesale deposits, (b) an Indian Airline, and (c) an Indian Tier-1 IT Exporter.

### Solutions

1. `F = 85.00 * (1.065 / 1.045) = INR 86.63`. Forward premium = `(86.6268 - 85.00)/85.00 = +1.91%`.
2. Price drop = `-USD 15/bbl`. Savings = `1.70 * 15 = USD 25.50 Billion`. CAD improvement = `25.50 / 4000 = 0.6375%` (`0.64%` of GDP) — a massive macro tailwind for INR and Indian bonds!
3. **Quad 3: Stagflation** (`Δg < 0`, `Δπ > 0`). Overweight: **Energy, Gold, Cash/Short T-Bills, Utilities**. Underweight/Short: **Long-Duration Growth/Tech Equities and Long-Duration Sovereign Bonds**.
4. **Quad 2: Reflation** (rising `Cu/Au` ratio signals industrial acceleration; rising real yields reflect strong growth/tightening). Bond portfolios should **shorten duration** (avoid long-maturity G-secs/Treasuries).
5. (a) **Bank:** Negative (higher funding costs + mark-to-market loss on SLR G-sec bond book + FII selling). (b) **Airline:** Doubly negative (ATF fuel and aircraft leases are USD-denominated). (c) **IT Exporter:** Positive hedge (USD revenues translate to ~5% higher INR top-line and expand EBIT margins by ~125–175 bps).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. Under Covered Interest Rate Parity, if `r_INR > r_USD`, the 1-year forward `USD/INR` trades at a: | Discount to spot | Premium to spot (more INR per USD) | Exact equality to spot | Negative value | **B** |
| 2. What happens to an emerging-market carry trade when the US Fed hikes rates unexpectedly while the EM central bank holds? | Carry spread widens and EM currency rallies | Carry spread compresses, triggering FII outflows and EM currency weakness | FX markets do not react | EM bond yields fall | **B** |
| 3. Which Indian equity sector suffers the sharpest input-cost squeeze when Brent crude spikes `+USD 20/bbl`? | Upstream Oil Producers (ONGC) | IT Services Exporters | Paints, Tyres & Aviation | Domestic Pharma | **C** |
| 4. What is the primary opportunity cost of holding non-yielding **Gold**? | Nominal equity dividends | Real risk-free interest rates (TIPS yields) | Crude oil prices | Corporate tax rates | **B** |
| 5. In the 4-Quadrant Macro Matrix, **Quad 1 (Goldilocks)** is defined by: | `Delta_g > 0` and `Delta_pi > 0` | `Delta_g > 0` and `Delta_pi < 0` | `Delta_g < 0` and `Delta_pi > 0` | `Delta_g < 0` and `Delta_pi < 0` | **B** |
| 6. In which Quadrant does a traditional **60% Equity / 40% Long-Bond** portfolio suffer simultaneous losses in both legs? | Quad 1 (Goldilocks) | Quad 3 (Stagflation) | Quad 4 (Deflation) | Never | **B** |
| 7. A sharply rising **Copper-to-Gold (`Cu/Au`)** ratio most strongly confirms: | Global recession (Quad 4) | Global industrial acceleration / Reflation | Deflationary liquidity trap | Imminent rate cuts | **B** |

---

## Glossary

- **Balance of Payments (BoP):** The complete record of a country's cross-border transactions, combining the Current Account (trade + remittances) and Capital Account (FDI + FII flows).
- **Carry Trade:** Borrowing in a low-interest-rate funding currency and investing in a higher-yielding currency to capture the interest-rate differential.
- **Copper-to-Gold Ratio (`Cu/Au`):** A real-time intermarket indicator comparing industrial demand (Copper) against safe-haven/monetary fear (Gold).
- **Covered Interest Rate Parity (CIRP):** The no-arbitrage pricing law linking spot FX, forward FX, and domestic vs foreign risk-free interest rates.
- **Current Account Deficit (CAD):** The shortfall when a country's imports of goods, services, and income outflows exceed its exports and remittances.
- **DXY (US Dollar Index):** A trade-weighted index measuring the US Dollar against six major developed-market currencies (Euro, Yen, Pound, Canadian Dollar, Krona, Franc).
- **Goldilocks (Quad 1):** The macro regime of accelerating growth (`Δg > 0`) and decelerating inflation (`Δπ < 0`), optimal for equities and credit.
- **Managed Float:** An exchange-rate regime (used by the RBI) where market forces set the currency level while the central bank intervenes via FX reserves to curb disorderly volatility.
- **Reflation (Quad 2):** Accelerating growth (`Δg > 0`) paired with accelerating inflation (`Δπ > 0`), favoring cyclicals, commodities, and short-duration bonds.
- **Stagflation (Quad 3):** Decelerating growth (`Δg < 0`) paired with accelerating inflation (`Δπ > 0`), where both stocks and bonds struggle while Gold, Energy, and Cash outperform.

**Next:** [3.1 — The Three Financial Statements, Annual Reports & Forensic Red Flags](../p3-fundamentals/01-financial-statements.md)
