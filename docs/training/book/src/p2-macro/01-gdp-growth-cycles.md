# 2.1 — GDP, Output Gap, IIP, PMI & Rate-of-Change Dynamics

> **Part II:** Macroeconomics — Growth, Inflation, Bonds & Cross-Asset Regimes | **Focus:** Real Economic Activity, Leading Indicators & Business-Cycle Equity Rotation | **PLO:** Diagnose growth regimes using second-derivative macro momentum and map business-cycle phases to sector positioning | **Prerequisites:** [1.1 — Money, Compounding, Logs & Exact Decimal Math](../p1-foundations/01-math-compounding.md) & [1.2 — How Capital Markets Work](../p1-foundations/02-markets-microstructure.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Construct Gross Domestic Product (GDP) from first principles via the Expenditure, Income, and Production (GVA) identities and separate real volume growth from price inflation using the GDP deflator.
2. Quantify the **Output Gap** between actual and potential GDP and explain why a positive gap signals inflationary overheating while a negative gap signals disinflationary slack.
3. Apply the institutional **Rate-of-Change (Second Derivative)** framework (`Δg` and consensus surprise) to explain why equity markets frequently rally on ugly growth prints and sell off on headline "strong" prints.
4. Distinguish **leading** (PMI, New Orders minus Inventories), **coincident** (IIP, retail sales), and **lagging** (unemployment, CPI) indicators, and link price elasticity of demand to earnings cyclicality.
5. Map the four stages of the business cycle (Recovery, Expansion, Peak/Overheating, Contraction) into systematic cyclical vs defensive sector tilts verified with exact `Decimal` code.

---

## Concept 1: GDP from First Principles — The Circular Flow, Three Lenses & The Deflator

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a tiny island town with only three businesses: a farmer who grows wheat, a miller who grinds flour, and a baker who sells bread. Every rupee a resident spends at the bakery becomes income for the baker, who pays the miller, who pays the farmer, who buys bread back from the bakery. Money does not disappear when you spend it — it goes around in a loop called the **circular flow of income and spending**.

If you want to measure how big this town's economy is over one year, you have three ways to count the exact same pile of activity without double-counting:

1. **Count what final customers spent at the cash register** (Expenditure approach).
2. **Count every rupee of wages, rent, interest, and profit earned** (Income approach).
3. **Count only the fresh value added at each factory gate** — wheat, plus milling margin, plus baking margin (Production / Gross Value Added approach).

Now suppose the baker sells the exact same 100 loaves of bread next year, except the price doubles from ₹50 to ₹100. Did the town get twice as rich? No — everyone is still eating 100 loaves! **Nominal GDP** doubled because prices doubled, while **Real GDP** (actual loaves baked) stayed completely flat. The ratio between the two is the **GDP Deflator**, which strips away price illusions to show true physical output.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

The three national-accounting identities must reconcile (up to statistical discrepancy and net product taxes):

```text
1. Expenditure Approach:
   GDP = C + I + G + (X - M)
   where:
     C = Private Consumption (households)
     I = Gross Fixed Capital Formation + Inventory Change (business & housing investment)
     G = Government Final Consumption & Public Capex
     X = Exports of goods & services
     M = Imports of goods & services

2. Income Approach:
   GDP = Wages + Rent + Interest + Corporate Profits + Depreciation + Net Indirect Taxes

3. Production (GVA) Approach:
   GDP = Sum(Gross Value Added across Agriculture, Industry, Services) + Product Taxes - Subsidies

4. Real vs Nominal GDP & GDP Deflator:
   GDP_Deflator  = (Nominal_GDP / Real_GDP) * 100
   1 + g_nominal = (1 + g_real) * (1 + pi_deflator)

5. Living Standards & Productivity:
   GDP_per_Capita = GDP / Population
   Real_GDP       = Total_Hours_Worked * Output_per_Hour (Labor Productivity)
```

Let us verify this with a realistic Indian macro example (figures in INR Lakh Crore; 1 Lakh Crore = INR 1 trillion) in exact `Decimal` arithmetic:

- **Year 1:** `Nominal_GDP = 250.0`, `Real_GDP = 200.0` (constant base-year prices) -> `Deflator_1 = 125.00`.
- **Year 2:** `C = 168.8`, `I = 90.0`, `G = 32.0`, `X = 62.0`, `M = 72.0` -> `Nominal_GDP = 280.8`; `Real_GDP = 216.0` -> `Deflator_2 = 130.00`.
- **Population:** `1.44` billion (`144` crore) -> Nominal GDP per capita = `INR 195,000`.

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Year 1 baseline (INR Lakh Crore)
nom_y1 = Decimal("250.0")
real_y1 = Decimal("200.0")
deflator_y1 = (nom_y1 / real_y1) * Decimal("100")

# Year 2 Expenditure components (INR Lakh Crore)
C = Decimal("168.8")
I = Decimal("90.0")
G = Decimal("32.0")
X = Decimal("62.0")
M = Decimal("72.0")

nom_y2 = C + I + G + (X - M)
real_y2 = Decimal("216.0")
deflator_y2 = (nom_y2 / real_y2) * Decimal("100")

g_nom = (nom_y2 - nom_y1) / nom_y1
g_real = (real_y2 - real_y1) / real_y1
pi_def = (deflator_y2 - deflator_y1) / deflator_y1

# Exact multiplicative identity check
lhs = Decimal("1") + g_nom
rhs = (Decimal("1") + g_real) * (Decimal("1") + pi_def)

# Per capita GDP (1 Lakh Crore = 10^12 INR; 1.44 billion = 1.44 * 10^9)
pop_billions = Decimal("1.44")
nom_per_capita_inr = (nom_y2 * Decimal("1000")) / pop_billions

print(f"Year 2 Nominal GDP : INR {nom_y2} Lakh Cr")
print(f"GDP Deflator Y1/Y2 : {q2(deflator_y1)} -> {q2(deflator_y2)}")
print(f"Nominal Growth     : {q2(g_nom * Decimal('100'))}%")
print(f"Real Growth        : {q2(g_real * Decimal('100'))}%")
print(f"Deflator Inflation : {q2(pi_def * Decimal('100'))}%")
print(f"Identity Check     : {lhs} == {rhs} -> {lhs == rhs}")
print(f"Nominal Per Capita : INR {q2(nom_per_capita_inr)}")
```

Exact output:
- Year 2 Nominal GDP = `INR 280.8 Lakh Cr`, Real Growth = `8.00%`, Deflator Inflation = `4.00%`, Nominal Growth = `12.32%`.
- Exact multiplicative check: `1.08 * 1.04 = 1.1232` (Notice that adding `8% + 4% = 12%` misses the `0.32%` cross-term!).
- Nominal GDP per capita = `INR 195,000.00`.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth 1: "Imports reduce GDP, so imports are bad."** In `C + I + G + (X - M)`, `-M` is purely an accounting subtraction so we do not double-count foreign goods already sitting inside `C` and `I`. If an Indian factory imports a German CNC machine worth INR 10 Cr, `I` rises by `+10` and `M` rises by `+10`, leaving current GDP unchanged while boosting *future* productive capacity.
- **Myth 2: "Higher Nominal GDP always equals booming corporate profits."** Corporate revenue is nominal, so equity earnings track **Nominal GDP** more closely than Real GDP — *until* inflation squeezes margins or forces the central bank to crush valuation multiples.
- **Myth 3: "Headline GDP captures everything."** GDP ignores the informal cash economy, unpaid household work, environmental depletion, and balance-sheet leverage. A debt-fueled construction boom inflates `I` today while planting tomorrow's non-performing assets (NPAs).

---

## Concept 2: Potential GDP & The Output Gap — Running Hot vs Running Cold

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Think of a highway designed to move 1,000 cars per hour smoothly at 80 km/h. That smooth speed limit is **Potential GDP** — the maximum output an economy can sustain using its workers, factories, and technology *without* causing traffic jams or overheating engines.

- When only 850 cars are on the highway, traffic flows easily with spare lanes. That is a **negative output gap** (economic slack): factories have idle machines, unemployment rises, and nobody has pricing power to hike prices.
- When 1,100 cars cram onto the highway, traffic crawls, tempers flare, and surge pricing kicks in. That is a **positive output gap** (overheating): employers fight over scarce engineers, wages jump, power grids strain, and inflation wakes up.

Central banks do not just stare at the speedometer (GDP growth); they stare at the **Output Gap** to decide whether to hit the gas (cut rates) or slam the brakes (hike rates).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Output Gap (%) = ((Y_actual - Y_potential) / Y_potential) * 100

Regime Interpretation:
  Output Gap > 0  --> Economy above capacity (inflationary pressure; hawkish RBI/Fed)
  Output Gap = 0  --> Full non-inflationary employment (NAIRU equilibrium)
  Output Gap < 0  --> Economic slack (disinflationary pressure; dovish RBI/Fed)
```

Suppose an economy's potential real GDP is `INR 210.0 Lakh Cr`:
- **Scenario A (Overheating):** Actual Real GDP = `INR 216.0 Lakh Cr` -> Output Gap = `+2.86%`.
- **Scenario B (Recessionary Slack):** Actual Real GDP = `INR 201.6 Lakh Cr` -> Output Gap = `-4.00%`.

```python
from decimal import Decimal, ROUND_HALF_UP

def output_gap_pct(y_actual: Decimal, y_potential: Decimal) -> Decimal:
    return ((y_actual - y_potential) / y_potential) * Decimal("100")

y_pot = Decimal("210.0")
gap_hot = output_gap_pct(Decimal("216.0"), y_pot)
gap_cold = output_gap_pct(Decimal("201.6"), y_pot)

print(f"Overheating Output Gap : {gap_hot.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}%")
print(f"Slack Output Gap       : {gap_cold.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}%")
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Potential GDP is unobservable in real time:** Unlike actual GDP, no government agency publishes a direct measurement of Potential GDP; economists estimate it via production functions (`Y = A * K^alpha * L^(1-alpha)`) or statistical filters (Hodrick-Prescott). Revisions can flip a "slack" estimate into "overheating" two years later!
- **Supply shocks shrink Potential GDP:** A war, pandemic lockdown, or energy embargo destroys supply capacity, shifting `Y_potential` *downward*. Suddenly, even mediocre actual growth produces a positive output gap and sticky inflation (stagflation).
- **Productivity miracles raise Potential GDP:** India's UPI digital payments stack, freight corridors, and AI automation raise Total Factor Productivity (`A`), letting the economy grow faster without triggering inflation.

---

## Concept 3: The ITPM Core Insight — Rate of Change (Second Derivative) & Consensus Surprise

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine driving up a hill. At the bottom, you press the accelerator and speed climbs from 20 km/h to 50 km/h. Your passengers feel pushed back into their seats — excitement! Near the top, you are still moving fast at 90 km/h, so the speedometer looks great, *but* you lift your foot off the gas and speed slips to 82 km/h. Passengers immediately lurch forward.

Financial markets are forward-looking discounting machines. They do **not** pay you for the static level of growth (`g_t`); they already priced that in six months ago! Markets re-price violently on two quantities:

1. **The Rate of Change of Growth (`Δg = g_t - g_{t-1}`)** — the *second derivative* of economic output. Is growth **accelerating** (`Δg > 0`) or **decelerating** (`Δg < 0`)?
2. **The Consensus Surprise (`Actual - Consensus`)** — did reality beat or miss what Wall Street and Dalal Street already embedded into stock prices?

This is why equities frequently **rocket higher** when GDP growth moves from `-4.0%` to `-1.5%` (terrible level, massively positive `Δg = +2.5%`, "less bad"!) and **sell off sharply** when GDP moves from `+7.8%` to `+7.4%` against a `+7.6%` consensus (great level, negative `Δg = -0.4%` and negative surprise `-20 bps`).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
First Derivative (YoY Growth Level):
  g_t = (Y_t - Y_{t-4}) / Y_{t-4}

Second Derivative (Growth Momentum / Acceleration):
  Delta_g_t = g_t - g_{t-1}
    Delta_g_t > 0  --> Accelerating (Bullish cyclical impulse)
    Delta_g_t < 0  --> Decelerating (Bearish cyclical impulse)

Consensus Surprise:
  Surprise_t = g_actual_t - g_consensus_t
```

```python
from decimal import Decimal

# Quarterly YoY Real GDP growth prints (%) and Street consensus (%)
quarters = [
    ("Q1", Decimal("6.0"), Decimal("6.0")),
    ("Q2", Decimal("7.2"), Decimal("6.6")),
    ("Q3", Decimal("7.8"), Decimal("7.5")),
    ("Q4", Decimal("7.4"), Decimal("7.6")),
    ("Q5", Decimal("6.6"), Decimal("7.0")),
]

print(f"{'Qtr':<4} {'Actual':>7} {'Cons':>7} {'Delta_g':>9} {'Surprise':>9} {'Impulse'}")
prev_g = None
for qtr, actual, cons in quarters:
    surprise = actual - cons
    if prev_g is None:
        delta_g_str = "   N/A"
        impulse = "Baseline"
    else:
        delta_g = actual - prev_g
        delta_g_str = f"{delta_g:+8.2f}%"
        impulse = "ACCELERATING (Risk-On)" if delta_g > Decimal("0") else "DECELERATING (Risk-Off)"
    print(f"{qtr:<4} {actual:>6.2f}% {cons:>6.2f}% {delta_g_str:>9} {surprise:+8.2f}% {impulse}")
    prev_g = actual
```

Look closely at **Q4**: headline GDP is a booming `+7.40%`, yet `Delta_g = -0.40%` and `Surprise = -0.20%`. Institutional macro desks start rotating *out* of high-beta cyclicals in Q4, while retail investors pile in reading "India grows 7.4%!" headlines.

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **GDP is a rear-view mirror:** Quarterly GDP prints arrive 1–2 months *after* the quarter ends and undergo multiple revisions. If you wait for the GDP press release to turn negative, equity markets have already dropped 15–25%. That is why institutions proxy `Δg` in real time using **leading indicators** (Concept 4).
- **Base-effect illusions in YoY growth:** If GDP crashed in Q1 last year due to a one-time shock, Q1 this year will print a huge YoY growth number even if sequential QoQ growth is stagnant. Always cross-check **QoQ seasonally adjusted annualized rates (SAAR)** alongside YoY prints.

---

## Concept 4: Leading, Coincident & Lagging Indicators — PMI, IIP & Elasticity

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you run a bicycle factory:
- **Leading Indicator:** New customer orders flooding your inbox while your warehouse shelves are empty. You *will* hire workers and ramp production next month.
- **Coincident Indicator:** The hum of assembly lines rolling out bicycles right now.
- **Lagging Indicator:** Your accountant's year-end payroll and bad-debt report arriving months after the boom or bust already happened.

In macroeconomics, the king of real-time leading indicators is the **Purchasing Managers' Index (PMI)** — surveyed monthly among factory and service-sector procurement heads (ISM in the US; HSBC/S&P Global India Manufacturing & Services PMI). Above **50.0** means expansion; below **50.0** means contraction. Even sharper than headline PMI is the **New Orders minus Inventories spread**: when new orders surge while inventories are lean, factories *must* increase output next quarter.

Meanwhile, **IIP (Index of Industrial Production)** and retail sales are **coincident** gauges of today's physical output, while the **unemployment rate** is **lagging** (firms fire workers only *after* profits fall and rehire only *after* recovery feels safe).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
1. PMI Diffusion Index:
   PMI = P_better + 0.5 * P_same
   (where P_better, P_same, P_worse are % of respondents; sum = 100)

2. PMI Forward Production Impulse:
   NO_Inv_Spread = PMI_New_Orders - PMI_Inventories
   > 0 --> Restocking boom ahead (leading GDP up by 3-6 months)
   < 0 --> Inventory glut (production cuts ahead)

3. IIP YoY Growth:
   IIP_YoY = ((IIP_t - IIP_{t-12}) / IIP_{t-12}) * 100

4. Price Elasticity of Demand (PED):
   PED = (% Change in Quantity Demanded) / (% Change in Price)
   |PED| < 1 --> Inelastic (essential goods: Pharma, FMCG, Utilities -> Defensive)
   |PED| > 1 --> Elastic   (discretionary goods: Autos, Luxury, Travel -> Cyclical)
```

```python
from decimal import Decimal, ROUND_HALF_UP

def pmi_score(pct_better: Decimal, pct_same: Decimal) -> Decimal:
    return pct_better + Decimal("0.5") * pct_same

# Survey: 42% better, 34% same, 24% worse
pmi = pmi_score(Decimal("42"), Decimal("34"))

# New Orders - Inventories spread across two months
spread_m1 = Decimal("58.4") - Decimal("51.2")  # +7.2 bullish restocking
spread_m2 = Decimal("49.1") - Decimal("54.6")  # -5.5 bearish inventory overhang

# IIP YoY growth (140.0 -> 148.4)
iip_yoy = ((Decimal("148.4") - Decimal("140.0")) / Decimal("140.0")) * Decimal("100")

# Price Elasticity of Demand
ped_pharma = Decimal("-2") / Decimal("10")     # -0.20 (inelastic -> defensive)
ped_autos = Decimal("-18") / Decimal("10")     # -1.80 (elastic -> cyclical)

print(f"Headline PMI           : {pmi}")
print(f"NO - Inv Spread (M1/M2): {spread_m1:+.1f} / {spread_m2:+.1f}")
print(f"IIP YoY Growth         : {iip_yoy.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}%")
print(f"PED (Pharma vs Autos)  : {ped_pharma} vs {ped_autos}")
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "PMI at 52 is always bullish."** If PMI fell from `58.0` -> `55.0` -> `52.0`, it is still above 50 (expanding), *but* its rate of change (`ΔPMI < 0`) is decelerating — cyclicals usually underperform during decelerations from 58 to 52. Conversely, a bounce from `43.0` to `47.5` (still below 50!) often marks the birth of a violent cyclical equity rally!
- **Manufacturing vs Services weight:** Manufacturing is only ~15–18% of Indian/US GDP, yet Manufacturing PMI moves markets disproportionately because goods inventories swing wildly across business cycles, driving corporate earnings volatility. Always monitor Services PMI too for wage and employment breadth.
- **IIP seasonality & mining/electricity distortions:** A single unusually hot summer spikes electricity generation in India's IIP without indicating industrial capex strength. Always strip out sub-components (Capital Goods, Infrastructure/Construction Goods, Consumer Durables).

---

## Concept 5: Mapping the Business Cycle to Equity Sectors

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Seasons dictate what clothes sell: raincoats in monsoon, woolens in winter. The economy has four seasons too, and different stock market sectors lead in each:

1. **Recovery (Early Cycle):** Growth is still low, but `Δg` flips sharply positive, PMI bottoms and turns up, and interest rates are low. **Credit-sensitive & early cyclicals** (Banks/Financials, Autos, Real Estate, Consumer Discretionary) surge first.
2. **Expansion (Mid Cycle):** Factories run near capacity, capex booms, and earnings broaden. **Industrials, Capital Goods, IT/Tech, and Metals** lead.
3. **Peak / Overheating (Late Cycle):** Output gap turns positive, inflation heats up, central banks hike rates, and `Δg` rolls over. **Energy, Commodities, and Inflation-Hedged Materials** outperform while rate-sensitive stocks crack.
4. **Contraction (Recession / Slowdown):** PMI drops below 50, `Δg < 0`, credit tightens, and discretionary demand collapses. Investors hide in inelastic earnings — **Pharma/Healthcare, FMCG/Consumer Staples, Utilities**, and sovereign bonds.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
+-----------------+------------------+----------------+---------------------------------------+
| Cycle Stage     | Growth & Delta_g | Output Gap/PMI | Leading Equity Sectors                |
+-----------------+------------------+----------------+---------------------------------------+
| 1. Recovery     | Low,  Delta_g>0  | Gap<0, PMI up  | Financials, Autos, Realty, Discr.     |
| 2. Expansion    | High, Delta_g>0  | Gap~0, PMI>55  | Industrials, Cap Goods, Tech/IT       |
| 3. Peak/Hot     | High, Delta_g<0  | Gap>0, PMI top | Energy, Materials, Staples transition |
| 4. Contraction  | Low,  Delta_g<0  | Gap<0, PMI<50  | Pharma, FMCG, Utilities (Defensives)  |
+-----------------+------------------+----------------+---------------------------------------+
```

```python
from decimal import Decimal

def classify_cycle_stage(pmi: Decimal, delta_pmi: Decimal, output_gap: Decimal) -> tuple[str, list[str]]:
    if delta_pmi > Decimal("0") and output_gap < Decimal("0"):
        return ("Recovery", ["Financials", "Autos", "Consumer Discretionary"])
    if delta_pmi >= Decimal("0") and pmi >= Decimal("50"):
        return ("Expansion", ["Industrials", "Capital Goods", "IT/Tech"])
    if delta_pmi < Decimal("0") and output_gap > Decimal("0"):
        return ("Peak / Overheating", ["Energy", "Materials", "Short-Duration Cash"])
    return ("Contraction", ["Pharma", "FMCG", "Utilities"])

samples = [
    ("Trough Turn", Decimal("48.5"), Decimal("3.2"), Decimal("-2.5")),
    ("Mid Boom",    Decimal("56.0"), Decimal("1.1"), Decimal("0.2")),
    ("Late Heat",   Decimal("53.0"), Decimal("-2.4"), Decimal("1.8")),
    ("Slump",       Decimal("46.2"), Decimal("-3.1"), Decimal("-1.4")),
]

for label, pmi, d_pmi, gap in samples:
    stage, leaders = classify_cycle_stage(pmi, d_pmi, gap)
    print(f"{label:<12} -> {stage:<19} | Overweight: {', '.join(leaders)}")
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Markets lead the economy by 6–9 months:** Financials and Autos usually bottom *inside* the late Contraction phase while newspaper headlines are still apocalyptic. Waiting for GDP confirmation makes you chronically late.
- **Sector definitions vary by country:** In India, IT Services (TCS, Infosys) earn most revenue in USD from US/EU enterprises — making Nifty IT sensitive to the **US business cycle** and USD/INR rather than India's domestic IIP!

---

## Step 4: The Feynman Blank-Page Checkpoint

Close this chapter, grab a blank sheet of paper, and teach these four ideas aloud in plain English:

1. **The Deflator Separation:** Explain to a non-finance friend why Nominal GDP can grow 12.32% when physical output only grew 8.00%, and why `1.08 * 1.04` does not equal `1.12`.
2. **The Second-Derivative Paradox:** Why can Nifty Bank rally +15% during a quarter when GDP growth is still negative (`-2.0%`), yet drop -10% on a day GDP prints `+7.4%`?
3. **The Inventory Whip:** Trace how a sharp drop in `PMI New Orders - Inventories` flows into IIP, corporate earnings, and unemployment — in exact chronological order.
4. **Elasticity to Beta:** Explain why a luxury automaker's profit swings five times harder across a recession than a generic pharmaceutical company's profit.

### Causal Transmission Diagram

```text
  [PMI New Orders - Inventories]  (Leading: t = 0)
                 |
                 v
  [Factory Utilization & IIP]     (Coincident: t + 2-3 mos)
                 |
                 v
  [Quarterly Real GDP & Delta_g]  (Confirming: t + 3-5 mos)
        /                  \
       v                    v
  [Output Gap > 0?]    [Corporate Earnings Revisions]
       |                    |
       v                    v
  [Inflation / RBI]    [Sector Rotation: Cyclicals <-> Defensives]
       |
       v
  [Unemployment Rate]  (Lagging: t + 6-9 mos)
```

---

## Tantra Verification Lab

### Lab Goal

Simulate a 4-quarter macro growth cycle where `Delta_g` shifts from accelerating (Q1–Q2) to decelerating (Q3–Q4). Compare static buy-and-hold returns on a Cyclical basket vs a Defensive basket against a **Second-Derivative Growth Rotation** rule using `decimal.Decimal` and Tantra's verified `tantra.quant` functions (`returns`, `mean`, `std_dev`). For a full multi-asset strategy implementation in the Tantra codebase, study `tantra-examples/examples/strategies/17_sector_rotation.py`.

### Verified Python Code

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns, mean, std_dev
from tantra_examples import SampleInstruments, synthetic_bars  # Verified Tantra backtest primitives

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def cumulative_return(period_rets: list[Decimal]) -> Decimal:
    equity = Decimal("1")
    for r in period_rets:
        equity *= (Decimal("1") + r)
    return equity - Decimal("1")

# Macro second-derivative regime signal (Delta_g in percentage points)
# Positive = Accelerating growth -> hold Cyclicals; Negative = Decelerating -> hold Defensives
delta_g_signals = [
    Decimal("1.20"),   # Q1: Acceleration
    Decimal("0.60"),   # Q2: Acceleration
    Decimal("-0.40"),  # Q3: Deceleration (even while GDP level stays high!)
    Decimal("-0.80"),  # Q4: Deceleration
]

# Deterministic quarterly price series (base = 100) for Cyclical vs Defensive indices
cyclical_prices = [
    Decimal("100.00"),
    Decimal("110.00"),
    Decimal("121.00"),
    Decimal("114.95"),
    Decimal("103.455"),
]
defensive_prices = [
    Decimal("100.00"),
    Decimal("102.00"),
    Decimal("104.04"),
    Decimal("107.1612"),
    Decimal("111.447648"),
]

cyc_rets = returns(cyclical_prices)
def_rets = returns(defensive_prices)

# Second-derivative rotation: allocate 100% Cyclical when Delta_g > 0 else 100% Defensive
rot_rets = [
    cyc_r if dg > Decimal("0") else def_r
    for dg, cyc_r, def_r in zip(delta_g_signals, cyc_rets, def_rets)
]

for name, r_series in [
    ("Static Cyclical ", cyc_rets),
    ("Static Defensive", def_rets),
    ("Delta_g Rotation", rot_rets),
]:
    cum = cumulative_return(r_series) * Decimal("100")
    avg = mean(r_series) * Decimal("100")
    vol = std_dev(r_series) * Decimal("100")
    print(f"{name} | Cum: {q2(cum):+6.2f}% | Mean/Qtr: {q2(avg):+5.2f}% | Vol/Qtr: {q2(vol):5.2f}%")
```

### Expected Output

```text
Static Cyclical  | Cum:  +3.46% | Mean/Qtr: +1.25% | Vol/Qtr: 10.31%
Static Defensive | Cum: +11.45% | Mean/Qtr: +2.75% | Vol/Qtr:  0.96%
Delta_g Rotation | Cum: +29.62% | Mean/Qtr: +6.75% | Vol/Qtr:  3.77%
```

*(Note: `Vol/Qtr` reflects sample standard deviation; if using a population divisor, volatility scales by `sqrt(3/4)`.)*

### Perturbation Challenge

1. **Lag Penalty:** Shift `delta_g_signals` by **1 quarter late** (simulating a trader who waits for official GDP releases instead of using leading PMI New Orders minus Inventories). Re-run the cumulative return — how much alpha evaporates from reacting one quarter late?
2. **Transaction Costs:** Deduct a `Decimal("0.0020")` (20 bps) round-trip switching cost every time the portfolio rotates between Cyclicals and Defensives. Does the rotation edge survive realistic NSE STT + brokerage + slippage?

### Hand-in Checklist

- [ ] Script runs with zero floats (`Decimal` only) and calls `tantra.quant.{returns, mean, std_dev}`.
- [ ] Computed both the unlagged and 1-quarter-lagged cumulative returns and explained the difference in 2 sentences.
- [ ] Inspected `tantra-examples/examples/strategies/17_sector_rotation.py` to compare how Tantra structures systematic rotation signals.

---

## Practice Problems

1. **Expenditure & Deflator Decomposition:** An economy posts `C = 140`, `I = 60`, `G = 25`, `X = 45`, `M = 50` (all INR Lakh Cr). Last year's Nominal GDP was `200` with a GDP Deflator of `125.0`. This year's Real GDP is `168`. Calculate this year's Nominal GDP, GDP Deflator, Real GDP growth, Deflator inflation, and verify the exact multiplicative growth identity.
2. **Output Gap Diagnosis:** Potential GDP is `INR 250 Lakh Cr`. Actual GDP grows from `240` to `255` over two years. Compute the initial and final output gaps and state whether the central bank's bias shifts hawkish or dovish.
3. **Second-Derivative Trap:** Country A prints YoY GDP growth of `7.0%` (previous quarter `7.8%`, consensus `7.4%`). Country B prints `-0.5%` (previous quarter `-2.5%`, consensus `-1.2%`). Which country's cyclical equities have the stronger short-term tailwind, and why?
4. **PMI Diffusion Math:** In a monthly manufacturing survey, `36%` of managers report higher new orders, `40%` report no change, and `24%` report lower orders. Compute the PMI New Orders index. If PMI Inventories sits at `58.5`, what does the spread warn?
5. **Elasticity & Margin Defense:** A discretionary retailer raises prices by `+5%` and unit volume falls `-9%`. A staple soap maker raises prices by `+5%` and unit volume falls `-1%`. Compute both Price Elasticities of Demand (`PED`) and approximate the % change in nominal revenue for each firm.

### Solutions

1. `Nominal GDP = 140 + 60 + 25 + (45 - 50) = 220`. `Real_1 = 200 / 1.25 = 160`. `Deflator_2 = (220 / 168) * 100 = 130.9524`. `g_real = (168 - 160)/160 = +5.00%`. `pi_def = (130.9524 - 125)/125 = +4.7619%`. `g_nom = (220 - 200)/200 = +10.00%`. Check: `1.05 * (220/168 / 1.25) = 1.05 * 1.04761905 = 1.1000` (exact!).
2. Initial Output Gap = `(240 - 250)/250 = -4.00%` (slack). Final Output Gap = `(255 - 250)/250 = +2.00%` (overheating). Central bank bias shifts decisively **hawkish**.
3. **Country B.** Despite the negative headline level (`-0.5%`), Country B has strongly positive acceleration (`Delta_g = +2.0%`) and a positive surprise (`+0.7%`), triggering short-covering and cyclical repricing. Country A has negative acceleration (`-0.8%`) and a negative surprise (`-0.4%`).
4. `PMI New Orders = 36 + 0.5 * 40 = 56.0`. Spread = `56.0 - 58.5 = -2.5`. Negative spread warns that inventories are piling up faster than orders — factories will likely trim production in coming months.
5. Retailer: `PED = -9 / 5 = -1.80` (elastic); Revenue multiplier = `1.05 * 0.91 = 0.9555` (`-4.45%` revenue drop). Soap maker: `PED = -1 / 5 = -0.20` (inelastic); Revenue multiplier = `1.05 * 0.99 = 1.0395` (`+3.95%` revenue gain).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. In `GDP = C + I + G + (X - M)`, why is `M` subtracted? | Imports destroy domestic wealth | To avoid double-counting foreign goods already inside `C`, `I`, and `G` | To punish trade deficits | Because imports are taxed | **B** |
| 2. If Real GDP grows `6.0%` and the GDP Deflator rises `5.0%`, exact Nominal GDP growth is: | `11.00%` | `11.30%` | `1.00%` | `30.00%` | **B** |
| 3. A persistent **positive** Output Gap (`Y_actual > Y_potential`) most directly signals: | Deflationary recession | Idle factory capacity | Overheating and rising inflationary pressure | Imminent central bank rate cuts | **C** |
| 4. Which combination typically sparks the strongest cyclical equity rally? | High GDP level, negative `Delta_g`, negative surprise | Negative GDP level, rising `Delta_g`, positive surprise | Stable GDP, falling PMI New Orders | Rising unemployment, peaking output gap | **B** |
| 5. Which of the following is the sharpest **leading** indicator of industrial output 3–6 months ahead? | Unemployment rate | Headline CPI | PMI New Orders minus Inventories | Last quarter's final GDP revision | **C** |
| 6. An Indian IIP index moving from `150.0` to `159.0` YoY indicates industrial output growth of: | `9.00%` | `6.00%` | `5.66%` | `15.90%` | **B** |
| 7. During the **Contraction** phase (`PMI < 50`, `Delta_g < 0`), which sector pair generally outperforms? | Autos & Real Estate | Metals & Capital Goods | Pharma & FMCG | Airlines & Luxury Retail | **C** |

---

## Glossary

- **Circular Flow of Income:** The macroeconomic identity that every rupee spent on final output becomes an equivalent rupee of factor income (wages, rent, interest, profit).
- **GDP Deflator:** The broadest economy-wide price index, equal to `(Nominal GDP / Real GDP) * 100`, measuring inflation across all domestically produced goods and services.
- **Gross Value Added (GVA):** Output value minus intermediate input costs at each production stage; sums across sectors plus net product taxes to equal GDP.
- **Output Gap:** The percentage difference between Actual Real GDP and Potential Real GDP (`(Y_actual - Y_potential) / Y_potential`), measuring slack vs overheating.
- **Potential GDP:** The highest sustainable level of real output an economy can produce at full employment without accelerating inflation.
- **Rate of Change (`Delta_g`):** The second derivative of economic output (`g_t - g_{t-1}`), measuring whether growth is accelerating or decelerating — the primary driver of equity repricing.
- **PMI (Purchasing Managers' Index):** A monthly diffusion survey of private-sector purchasing managers where readings above `50.0` indicate expansion and below `50.0` indicate contraction.
- **IIP (Index of Industrial Production):** A coincident monthly volume index tracking physical output across Mining, Manufacturing, and Electricity.
- **Price Elasticity of Demand (PED):** The ratio `%ΔQuantity / %ΔPrice`; low `|PED|` defines defensive earnings, while high `|PED|` drives cyclical earnings swings.

**Next:** [2.2 — Inflation (CPI/WPI/PCE), Monetary Policy (RBI/Fed) & Fiscal Policy](02-inflation-central-banks.md)
