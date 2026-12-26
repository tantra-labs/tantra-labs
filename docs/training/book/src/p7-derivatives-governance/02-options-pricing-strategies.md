# 7.2 — Options from First Principles: Payoffs, Put-Call Parity, Black-Scholes & Greeks

> **Part VII:** Derivatives, Hedging, Research Output & SEBI Governance
> **Focus:** Option payoffs, moneyness, model-free Put-Call Parity, Black-Scholes-Merton intuition, Implied Volatility & skew, the five Greeks, Gamma-Theta trade-off, and multi-leg spreads
> **PLO:** Price and hedge European options, detect parity arbitrage, diagnose IV crush and Gamma-Theta exposure, and engineer risk-defined multi-leg strategies
> **Prerequisites:** [7.1 — Forwards & Futures: Cost of Carry, Basis, Margin, Rollover & FX](01-forwards-futures.md)

## Learning Objectives

- Distinguish **rights** (long options) from **obligations** (short options) and decompose every premium into **Intrinsic Value** and **Time Value**.
- Derive **Put-Call Parity** by replicating a synthetic forward—without needing Black-Scholes—and build conversion/reversal arbitrage when parity breaks.
- Explain the five **Black-Scholes-Merton (BSM)** inputs physically and interpret **Implied Volatility (IV)**, **IV Crush**, and the **Volatility Skew**.
- Compute and apply **Delta, Gamma, Theta, Vega, and Rho**, including the fundamental **Gamma-Theta breakeven move** identity.
- Construct and evaluate **Covered Calls, Protective Puts, Debit/Credit Spreads, Straddles, Strangles, and Iron Condors** by max profit, max loss, and breakevens.

---

## Concept 1: Option Payoffs & Moneyness

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A futures contract is a **marriage**: both sides are locked in, win or lose. An option is a **refundable movie reservation**—except the small booking fee (the **Premium**) is non-refundable!
- A **Call Option** is the *right* (not obligation) to **buy** an asset at a fixed Strike Price `K` on or before expiry.
- A **Put Option** is the *right* (not obligation) to **sell** an asset at a fixed Strike Price `K` on or before expiry (think of car insurance: if your car crashes, the insurer pays you the guaranteed strike value).

Because the **Buyer (Long)** can simply walk away if the deal looks ugly, their maximum loss is capped at the premium paid, while upside is asymmetric. The **Seller / Writer (Short)** collects the premium upfront like an insurance company—earning small steady rent most months, but facing large (or theoretically unlimited on naked calls) payouts when disaster strikes.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For a European option (exercisable *only* at expiry `T`, which governs all NSE index and stock options—unlike US single-stock American options exercisable early):

```text
Long Call Payoff at Expiry = max(S_T - K, 0) - C
Long Put  Payoff at Expiry = max(K - S_T, 0) - P
Short Call Payoff          = C - max(S_T - K, 0)
Short Put  Payoff          = P - max(K - S_T, 0)

Option Premium = Intrinsic_Value + Time_Value
  Call Intrinsic = max(S - K, 0)   |   Put Intrinsic = max(K - S, 0)
  ITM: Intrinsic > 0  |  ATM: S ≈ K  |  OTM: Intrinsic = 0 (100% Time Value)
```

Let's evaluate a 1-lot (`75` units) NIFTY `24,000 CE` bought for `₹320`, and decompose two live options when NIFTY spot is `₹24,000`.

```python
from decimal import Decimal

S = Decimal("24000")
lot = Decimal("75")

# 1) Decomposition into Intrinsic Value + Time Value
for label, strike, prem in [
    ("ITM 23800 CE", Decimal("23800"), Decimal("450")),
    ("ATM 24000 CE", Decimal("24000"), Decimal("320")),
    ("OTM 24200 CE", Decimal("24200"), Decimal("210")),
]:
    intrinsic = max(S - strike, Decimal("0"))
    time_val = prem - intrinsic
    print(f"{label}: Premium=₹{prem} | Intrinsic=₹{intrinsic} | Time Value=₹{time_val}")

# 2) Expiry P&L for Long 24000 CE @ ₹320 (Breakeven = 24,320)
K, C = Decimal("24000"), Decimal("320")
for S_T in [Decimal("23800"), Decimal("24320"), Decimal("24600")]:
    pnl_lot = (max(S_T - K, Decimal("0")) - C) * lot
    print(f"At S_T=₹{S_T}: Net P&L per lot = ₹{pnl_lot:+,.2f}")
```

Exact output:
- `ITM 23800 CE: Premium=₹450 | Intrinsic=₹200 | Time Value=₹250`
- `ATM 24000 CE: Premium=₹320 | Intrinsic=₹0 | Time Value=₹320`
- `OTM 24200 CE: Premium=₹210 | Intrinsic=₹0 | Time Value=₹210`
- `At S_T=₹23800: Net P&L per lot = ₹-24,000.00` (capped max loss)
- `At S_T=₹24320: Net P&L per lot = ₹+0.00` (breakeven)
- `At S_T=₹24600: Net P&L per lot = ₹+21,000.00`

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Pin Risk & STT Exercise Trap (India):** On NSE, physically settled ITM stock options and cash-settled index options that expire *barely* in-the-money (even `₹0.05` ITM) trigger **Securities Transaction Tax (STT) on the exercise value** (intrinsic value under current rules, historically full notional—still painful on tiny ITM ticks plus physical delivery obligation for stocks!). Always square off ITM options before 3:25 PM on expiry.
- **Early Exercise on American Options (Global Markets):** While Indian equity options are European, US single-stock options are American. Deep ITM calls before a big ex-dividend date or deep ITM puts under high interest rates can be exercised early, breaking European-only assumptions.

---

## Concept 2: Put-Call Parity (Zero-Black-Scholes Derivation)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine two boxes that promise the **exact same payout** on expiry day, no matter whether NIFTY crashes to 15,000 or rockets to 35,000:
- **Box A:** Buy 1 Call (`K`) + Sell 1 Put (`K`). If `S_T > K`, you exercise your Call and buy at `K`. If `S_T < K`, the Put buyer forces you to buy at `K`. Either way, **you MUST buy the asset at `K`**. That is a **Synthetic Forward**!
- **Box B:** Buy the underlying asset today (`S0`) and borrow the present value of `K` (`K × e^(-rT)`) so that at expiry you owe exactly `K`. Your net value at expiry is `S_T - K`—**identical to Box A**!

Since Box A and Box B pay the exact same Rupee in every possible universe, they MUST cost the exact same Rupee today. Notice we used **zero assumptions about volatility, normal distributions, or Black-Scholes**!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Put-Call Parity (European, non-dividend):
  C - P = S0 - K × exp(-r × T)

With continuous dividend yield q:
  C - P = S0 × exp(-q × T) - K × exp(-r × T)

Arbitrage Rule:
  If P_mkt > C - S0 + PV(K)  -->  REVERSAL: Sell Put, Buy Call, Short Spot, Invest PV(K)
  If C_mkt > P + S0 - PV(K)  -->  CONVERSION: Sell Call, Buy Put, Buy Spot, Borrow PV(K)
```

Verify with `S0 = ₹24,000`, `K = ₹24,000`, `r = 7%`, `T = 30/365`, Call `C = ₹380.00`, and an overpriced market Put `P_mkt = ₹270.00`:

```python
from decimal import Decimal, ROUND_HALF_UP

S0 = Decimal("24000")
K = Decimal("24000")
r = Decimal("0.07")
T = Decimal("30") / Decimal("365")
C_mkt = Decimal("380.00")
P_mkt = Decimal("270.00")

pv_K = K * (-r * T).exp()
fair_P = C_mkt - (S0 - pv_K)
arb_profit = P_mkt - fair_P

print(f"PV(K):          ₹{pv_K.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
print(f"Fair Put Price: ₹{fair_P.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
print(f"Parity Arb/pt:  ₹{arb_profit.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)} (Reversal trade)")
```

Exact output:
- `PV(K):          ₹23862.31`
- `Fair Put Price: ₹242.31`
- `Parity Arb/pt:  ₹27.69 (Reversal trade)` — Notice why ATM Calls always cost more than ATM Puts (`₹380` vs `₹242.31`) when interest rates are positive: holding cash earns `₹137.69` of interest over 30 days!

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Hard-to-Borrow Stocks:** In single-stock options, if shorting the spot stock carries a 25% annualized borrow fee (SLB cost), `P_mkt` can legitimately trade way above `C - S0 + PV(K)` without being free arbitrage—the "excess" Put price is simply the market's shadow borrow rate.
- **Wide Bid-Ask Spreads in Illiquid Strikes:** Mid-prices may look like a ₹10 parity violation, while executing at the actual bid/ask turns it into a ₹5 loss.

---

## Concept 3: Black-Scholes-Merton Intuition & Implied Volatility

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine pricing flood insurance for a coastal house. The insurer cares about five simple knobs:
1. **Current sea level (`S`)** vs **House floor height (`K`)** — how close is the water to flooding you?
2. **Policy duration (`T`)** — a 1-year policy has far more time for a storm than a 1-day policy.
3. **Interest rate (`r`)** — how much interest the insurer earns on your premium before any claim.
4. **Storminess (`σ`, Volatility)** — calm pond or monsoon hurricane?

Notice something magical: the first four inputs (`S, K, T, r`) are observable facts on your screen. Only **Volatility (`σ`)** is unknown! So traders flip Black-Scholes backwards: plug in the *observed market price* of an option and solve for the volatility `σ` that makes the formula match. That solved number is **Implied Volatility (IV)**—the market's live price of fear and insurance.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Black-Scholes-Merton (European Call & Put, q = 0):
  d1 = [ ln(S / K) + (r + 0.5 × σ²) × T ] / (σ × sqrt(T))
  d2 = d1 - σ × sqrt(T)

  C  = S × N(d1) - K × exp(-r × T) × N(d2)
  P  = K × exp(-r × T) × N(-d2) - S × N(-d1)

Quick Mental Check (Forward ATM Call):  C ≈ 0.4 × S × σ × sqrt(T)
```

- `N(d2)` is the risk-neutral probability that the Call finishes in-the-money.
- `N(d1)` is the **Delta**—the exact share count needed to replicate the Call dynamically.

Let's price our `S = 24,000`, `K = 24,000`, `T = 30/365`, `r = 7%`, `σ = 15%` NIFTY ATM Call & Put using pure `Decimal` math (with Abramowitz-Stegun polynomial `N(x)` accurate to `10^-7`):

```python
from decimal import Decimal, ROUND_HALF_UP

def norm_cdf(x: Decimal) -> Decimal:
    # Pure Decimal Abramowitz-Stegun approximation (zero floats)
    sign = Decimal("1") if x >= Decimal("0") else Decimal("-1")
    ax = abs(x)
    t = Decimal("1") / (Decimal("1") + Decimal("0.2316419") * ax)
    poly = (
        Decimal("0.319381530") * t
        - Decimal("0.356563782") * (t ** 2)
        + Decimal("1.781477937") * (t ** 3)
        - Decimal("1.821255978") * (t ** 4)
        + Decimal("1.330274429") * (t ** 5)
    )
    inv_sqrt_2pi = Decimal("0.3989422804014327")
    pdf = inv_sqrt_2pi * (-(ax ** 2) / Decimal("2")).exp()
    cdf_pos = Decimal("1") - pdf * poly
    return cdf_pos if sign > Decimal("0") else (Decimal("1") - cdf_pos)

S, K, r, sigma = Decimal("24000"), Decimal("24000"), Decimal("0.07"), Decimal("0.15")
T = Decimal("30") / Decimal("365")
sqrt_T = T.sqrt()

d1 = ((S / K).ln() + (r + Decimal("0.5") * sigma * sigma) * T) / (sigma * sqrt_T)
d2 = d1 - sigma * sqrt_T
pv_K = K * (-r * T).exp()

call_px = S * norm_cdf(d1) - pv_K * norm_cdf(d2)
put_px = pv_K * norm_cdf(-d2) - S * norm_cdf(-d1)

print(f"d1={d1:.4f}, d2={d2:.4f} | N(d1)={norm_cdf(d1):.4f} | N(d2)={norm_cdf(d2):.4f}")
print(f"BSM ATM Call: ₹{call_px.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
print(f"BSM ATM Put:  ₹{put_px.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
```

Exact output:
- `d1=0.1553, d2=0.1123 | N(d1)=0.5617 | N(d2)=0.5447`
- `BSM ATM Call: ₹483.07` | `BSM ATM Put: ₹345.38` (Check Put-Call Parity: `483.07 - 345.38 = ₹137.69 = S - PV(K)`!)

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **IV Crush After Earnings / RBI / Union Budget:** Before a binary event, IV surges (say from 20% to 45%). The moment results are announced, uncertainty evaporates and IV collapses back to 25%. A naive buyer of calls can predict the stock direction *correctly* (+2%) and still lose 40% of their premium because the `-20` vol-point **IV Crush** dwarfs the directional gain!
- **Volatility Skew & Smile:** BSM assumes constant `σ` across all strikes. In reality, equity indices exhibit a steep **Put Skew** (OTM puts trade at much higher IV than OTM calls) because institutions pay up for crash protection and markets fall faster than they rise.
- **Fat Tails & Jumps:** BSM assumes continuous geometric Brownian motion—zero overnight gaps. Real markets gap 5%–10% on geopolitical shocks, making naked short OTM options far riskier than BSM predicts.

---

## Concept 4: The Five Greeks & the Gamma-Theta Trade-Off

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Driving a car down a highway explains all five Greeks instantly:
- **Delta (`Δ`):** Your **speed** (how many Rupees your option moves per ₹1 move in the stock; also a rough estimate of finishing ITM).
- **Gamma (`Γ`):** Your **accelerator pedal** (how fast your speed/Delta changes as the stock moves—convexity that helps buyers and hurts sellers!).
- **Theta (`Θ`):** Your **fuel burn** (how many Rupees of time value melt away every single day you sit still).
- **Vega (`ν`):** Your **weather gauge** (how many Rupees your option gains when Implied Volatility rises by 1%).
- **Rho (`ρ`):** Your **toll interest rate** (sensitivity to a 1% move in interest rates—smallest for short-dated options).

Now behold the deepest law of options trading—the **Gamma-Theta Trade-Off**: there is no free convexity! If you are **Long Gamma** (your option accelerates in your favor on big moves), you MUST pay **Negative Theta** (daily time-decay rent). If you are **Short Gamma** (collecting positive Theta rent every day), a sudden explosive move accelerates losses against you exponentially.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Second-Order Option P&L Expansion:
  dV ≈ Delta·dS + 0.5·Gamma·(dS)² + Theta·dt + Vega·dσ + Rho·dr

BSM Greeks (Call, q = 0):
  Delta_C = N(d1)                         |  Delta_P = N(d1) - 1
  Gamma   = φ(d1) / (S × σ × sqrt(T))     |  (identical for Call & Put)
  Vega    = S × φ(d1) × sqrt(T) / 100     |  (per +1% IV move)
  Theta_C = [ -(S·φ(d1)·σ)/(2·sqrt(T)) - r·K·exp(-rT)·N(d2) ] / 365
  Rho_C   = K × T × exp(-rT) × N(d2) / 100

Gamma-Theta Breakeven Daily Move (Delta-Hedged):
  |dS_daily| ≈ sqrt( 2 × |Theta_vol_daily| / Gamma ) = S × σ / sqrt(365)
```

```python
from decimal import Decimal, ROUND_HALF_UP

S, K, r, sigma = Decimal("24000"), Decimal("24000"), Decimal("0.07"), Decimal("0.15")
T = Decimal("30") / Decimal("365")
sqrt_T = T.sqrt()
d1 = Decimal("0.155291")
N_d1, N_d2 = Decimal("0.561705"), Decimal("0.544702")
phi_d1 = Decimal("0.39894228") * (-(d1 ** 2) / Decimal("2")).exp()
pv_K = K * (-r * T).exp()

gamma = phi_d1 / (S * sigma * sqrt_T)
vega_1pct = (S * phi_d1 * sqrt_T) / Decimal("100")
theta_vol_daily = (-(S * phi_d1 * sigma) / (Decimal("2") * sqrt_T)) / Decimal("365")
theta_total_daily = theta_vol_daily - (r * pv_K * N_d2) / Decimal("365")
rho_1pct = (pv_K * T * N_d2) / Decimal("100")

breakeven_move = (Decimal("2") * abs(theta_vol_daily) / gamma).sqrt()

print(f"Delta(C)={N_d1:.4f} | Gamma={gamma:.6f} | Vega(1%)=₹{vega_1pct:.2f}")
print(f"Daily Theta=₹{theta_total_daily:.2f} | Rho(1%)=₹{rho_1pct:.2f}")
print(f"Gamma-Theta Breakeven Daily Move: ±{breakeven_move.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)} pts")
```

Exact output:
- `Delta(C)=0.5617 | Gamma=0.000382 | Vega(1%)=₹27.12`
- `Daily Theta=₹-9.27 | Rho(1%)=₹10.68`
- `Gamma-Theta Breakeven Daily Move: ±188.4 pts` (Check: `24,000 × 0.15 / sqrt(365) = 188.4` pts! Realized daily swings larger than `188.4` pts reward long-gamma buyers; smaller swings reward short-gamma sellers.)

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **0-DTE Gamma Explosion:** On expiry afternoon, ATM Gamma shoots toward infinity while Delta flips from `0.00` to `1.00` on a 30-point NIFTY wiggle. A short straddle that looked safe at 2:00 PM can suffer a catastrophic **Gamma Squeeze** by 3:15 PM.
- **Vanna & Charm (Cross-Greeks):** Delta is not static when IV or time changes! If IV crashes (Vega drops), OTM options lose Delta sharply (Vanna), leaving naive static Delta hedges misaligned.

---

## Concept 5: Core Multi-Leg Option Strategies

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Single options are raw Lego bricks: directional, exposed to IV crush, or carrying unlimited short risk. By snapping two or four options together, you sculpt exact payoff landscapes:
- **Want steady rent on stocks you already own?** Sell an OTM Call (**Covered Call**).
- **Want crash insurance?** Buy an OTM Put (**Protective Put**).
- **Want cheaper directional bets without massive IV/Theta bleed?** Buy a closer strike and sell a further strike (**Debit Spread**).
- **Betting the market stays calm inside a fenced yard?** Sell an OTM Put Spread AND an OTM Call Spread (**Iron Condor**)—defined max profit, defined max loss!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

| Strategy | Construction | Market View | Max Profit | Max Loss |
| :--- | :--- | :--- | :--- | :--- |
| **Covered Call** | Long Stock + Short OTM Call | Neutral / Mildly Bullish | `(K - S0) + C` | `S0 - C` (down to 0) |
| **Protective Put** | Long Stock + Long OTM Put | Bullish + Crash Hedge | Unlimited | `(S0 - K) + P` |
| **Bull Call Spread** | Long `K1` CE + Short `K2` CE (`K1 < K2`) | Moderately Bullish | `(K2 - K1) - Net_Debit` | `Net_Debit` |
| **Bear Put Spread** | Long `K2` PE + Short `K1` PE (`K1 < K2`) | Moderately Bearish | `(K2 - K1) - Net_Debit` | `Net_Debit` |
| **Bull Put Credit Spread** | Short `K2` PE + Long `K1` PE | Neutral / Bullish | `Net_Credit` | `(K2 - K1) - Net_Credit` |
| **Long Straddle** | Long ATM Call + Long ATM Put | Explosive Move (Either Way) | Unlimited | `C + P` |
| **Short Strangle** | Short OTM Call + Short OTM Put | Range-Bound / Falling IV | `C + P` | Unlimited |
| **Iron Condor** | Bull Put Credit + Bear Call Credit | Range-Bound (Risk-Defined) | `Total_Credit` | `Wing_Width - Total_Credit` |

Let's verify a 1-lot (`75`) NIFTY **Iron Condor** (`S = 24,000`): Short `24,300 CE @ ₹140` + Long `24,500 CE @ ₹70` + Short `23,700 PE @ ₹130` + Long `23,500 PE @ ₹65`.

```python
from decimal import Decimal

lot = Decimal("75")
short_ce_k, short_ce_p = Decimal("24300"), Decimal("140")
long_ce_k, long_ce_p = Decimal("24500"), Decimal("70")
short_pe_k, short_pe_p = Decimal("23700"), Decimal("130")
long_pe_k, long_pe_p = Decimal("23500"), Decimal("65")

net_credit = (short_ce_p - long_ce_p) + (short_pe_p - long_pe_p)
wing_width = long_ce_k - short_ce_k
max_profit_lot = net_credit * lot
max_loss_lot = (wing_width - net_credit) * lot
upper_be = short_ce_k + net_credit
lower_be = short_pe_k - net_credit

print(f"Net Credit: ₹{net_credit}/pt | Max Profit/Lot: ₹{max_profit_lot:,}")
print(f"Max Loss/Lot: ₹{max_loss_lot:,} | Breakevens: [{lower_be}, {upper_be}]")
```

Exact output:
- `Net Credit: ₹135/pt | Max Profit/Lot: ₹10,125`
- `Max Loss/Lot: ₹4,875 | Breakevens: [23565, 24435]`

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Skewed Risk-Reward Illusion on Short Strangles:** A short strangle with 85% probability of profit feels like an ATM cash machine—until one 2-sigma gap event wipes out 14 months of collected premiums in a single morning ("picking up pennies in front of a steamroller"). Always define tail wings (Iron Condor) or maintain strict stop-loss/hedging rules.
- **Legging Risk:** Entering multi-leg spreads one leg at a time exposes you to adverse market ticks between fills; institutional desks route atomic spread orders or hedge the short leg *after* securing the protective long wing.

---

## Step 4: The Feynman Blank-Page Checkpoint

1. Derive Put-Call Parity on a blank page by writing down the exact expiry payoff table of `(Long Call + Short Put)` for both `S_T > K` and `S_T <= K`.
2. Explain to a junior analyst why buying an ATM Straddle *the day before* Infosys earnings can lose money even if Infosys gaps 3% on results day.
3. Write down the Gamma-Theta trade-off: why must a long-gamma trader bleed Theta, and what daily realized move is required to break even?
4. Sketch the expiry payoff diagram of an Iron Condor and label its exact upper/lower breakevens, max profit plateau, and capped wings.

### ASCII Payoff Diagram: NIFTY Iron Condor (`23500/23700/24300/24500`, Net Credit = `₹135`)

```text
  P&L / pt
   +135 |                  _________________________   <-- Max Profit (+₹135/pt)
        |                 /                         \
      0 +----------------*---------------------------*-----------------> S_T
        |               / 23565                 24435 \
    -65 |______________ /                             \ _______________ <-- Max Loss (-₹65/pt)
                     23500  23700                 24300  24500
                    (L-PE) (S-PE)                 (S-CE) (L-CE)
```

---

## Tantra Verification Lab

**Lab Goal:** Cross-check our first-principles Black-Scholes price, Greeks, and Implied Volatility against Tantra's official `tantra.options` engine (`bs_price`, `bs_greeks`, `implied_volatility`). Explore the full suite of runnable scripts:
- `tantra-examples/examples/13_black_scholes_greeks.py`
- `tantra-examples/examples/options/01_option_chain.py`
- `tantra-examples/examples/options/02_greeks_calculation.py`
- `tantra-examples/examples/options/03_backtest_straddle.py`
- `tantra-examples/examples/options/04_backtest_iron_condor.py`

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.options import bs_price, bs_greeks, implied_volatility

S = Decimal("24000")
K = Decimal("24000")
T = Decimal("30") / Decimal("365")
r = Decimal("0.07")
sigma = Decimal("0.15")

# 1. Price European Call & Put via Tantra's verified options engine
c_px = Decimal(str(bs_price(S, K, T, r, sigma, "call")))
p_px = Decimal(str(bs_price(S, K, T, r, sigma, "put")))

# 2. Verify Put-Call Parity residual == 0.00
parity_rhs = S - K * (-r * T).exp()
parity_err = abs((c_px - p_px) - parity_rhs)

# 3. Extract Greeks & Invert Implied Volatility
g = bs_greeks(S, K, T, r, sigma, "call")
iv_recovered = Decimal(str(implied_volatility(c_px, S, K, T, r, "call")))

print(f"Tantra Call=₹{c_px.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)} | Put=₹{p_px.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
print(f"Put-Call Parity Residual: ₹{parity_err.quantize(Decimal('0.0001'))}")
print(f"Delta={Decimal(str(g.delta)):.4f} | Gamma={Decimal(str(g.gamma)):.6f} | Vega={Decimal(str(g.vega)):.2f}")
print(f"Recovered IV: {(iv_recovered * Decimal('100')).quantize(Decimal('0.01'))}% (Input: 15.00%)")
```

**Expected Output:**
- `Tantra Call=₹483.07 | Put=₹345.38`
- `Put-Call Parity Residual: ₹0.0000`
- `Delta=0.5617 | Gamma=0.000382`
- `Recovered IV: 15.00% (Input: 15.00%)`

**Perturbation Challenge:**
1. Shrink `T` from `30` days down to `1` day (`Decimal("1") / Decimal("365")`) at the same ATM strike. Measure the exact factor by which **Gamma explodes** and **daily Theta accelerates**.
2. Run `tantra-examples/examples/options/03_backtest_straddle.py` and `04_backtest_iron_condor.py` and compare max drawdown of the uncapped straddle against the risk-defined Iron Condor.

**Hand-in Checklist:**
- [ ] Put-Call Parity residual verified to `₹0.0000`.
- [ ] IV recovery verified within `0.01%` of input volatility.
- [ ] Executed `13_black_scholes_greeks.py` and `options/01_option_chain.py` through `04_backtest_iron_condor.py`.

---

## Practice Problems

1. **Intrinsic vs Time Value:** Reliance spot is `₹2,950`. The `3,000 PE` trades at `₹95`. Identify its moneyness (ITM/ATM/OTM), Intrinsic Value, and Time Value.
2. **Put-Call Parity Arbitrage:** A non-dividend stock trades at `₹1,000`. The 6-month (`T = 0.5`) `1,000 CE` trades at `₹90` and `1,000 PE` trades at `₹45`. Risk-free rate `r = 6%` continuous (`exp(-0.03) = 0.970446`). Is parity violated? Calculate the exact arbitrage profit per share.
3. **Delta-Gamma P&L Approximation:** You hold 1 Call with `Delta = +0.50`, `Gamma = +0.02`, `Theta = -₹4/day`. Over 1 day, the stock jumps `+₹20`. Estimate your new Call P&L using the Delta-Gamma-Theta expansion.
4. **Bull Call Spread:** You buy a NIFTY `24,000 CE` at `₹340` and sell a `24,400 CE` at `₹150` (lot size `75`). Compute net debit, max profit, max loss, and breakeven point.
5. **Short Straddle Breakevens:** You sell a NIFTY `24,000 CE` at `₹280` and sell a `24,000 PE` at `₹220`. What are your exact upper and lower breakevens, and what happens to your position if IV spikes `+5%` overnight?

### Solutions

1. For a Put, `K > S` (`3,000 > 2,950`), so it is **ITM**. Intrinsic Value = `3,000 - 2,950 = ₹50`. Time Value = `95 - 50 = ₹45`.
2. `PV(K) = 1,000 × 0.970446 = ₹970.45`. Fair `C - P = 1,000 - 970.45 = ₹29.55`. Market `C - P = 90 - 45 = ₹45.00` (Call overpriced / Put underpriced by `45.00 - 29.55 = ₹15.45`). Arbitrage (Conversion): Sell Call (`+90`), Buy Put (`-45`), Buy Stock (`-1,000`), Borrow `PV(K)` (`+970.45`) → immediate risk-free profit = `₹15.45` per share!
3. `dV ≈ (0.50 × 20) + 0.5 × 0.02 × (20²) + (-4 × 1) = 10 + 4 - 4 = +₹10.00`.
4. Net Debit = `340 - 150 = ₹190/pt` → Max Loss = `190 × 75 = ₹14,250`. Spread Width = `400` pts → Max Profit = `(400 - 190) × 75 = 210 × 75 = ₹15,750`. Breakeven = `24,000 + 190 = 24,190`.
5. Total Credit = `280 + 220 = ₹500`. Upper Breakeven = `24,500`; Lower Breakeven = `23,500`. Since you are **short Vega** on both legs, a `+5%` IV spike causes immediate MTM losses even if NIFTY does not move.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. What is the Time Value of an OTM option? | Zero | Equal to its full premium | Equal to `S - K` | Negative | **B** |
| 2. Put-Call Parity requires which assumption? | Constant volatility | Log-normal returns | No-arbitrage & European exercise | Zero interest rates | **C** |
| 3. Which Greek measures how fast Delta changes per ₹1 stock move? | Vega | Theta | Rho | Gamma | **D** |
| 4. Which trader benefits from **IV Crush** after earnings? | Long Straddle | Long ATM Call | Short Iron Condor | Long OTM Put | **C** |
| 5. As expiry approaches (`T -> 0`), ATM Gamma: | Drops to zero | Explodes sharply upward | Turns negative | Equals Vega | **B** |
| 6. What is the maximum loss of a Bull Call Spread? | Unlimited | Strike width | Net Debit paid | Net Credit received | **C** |
| 7. Equity index OTM Puts usually trade at higher IV than OTM Calls due to: | Put Skew (crash hedge demand) | Dividend yield | Zero Vega | Arithmetic error | **A** |

---

## Glossary

- **Black-Scholes-Merton (BSM):** Closed-form partial differential equation pricing model for European options based on dynamic Delta-hedging.
- **Delta (`Δ`):** Rate of change of an option's price with respect to a ₹1 change in the underlying asset; directional hedge ratio.
- **Gamma (`Γ`):** Rate of change of Delta with respect to a ₹1 change in the underlying; measures convexity and acceleration.
- **Implied Volatility (IV):** Annualized volatility parameter backed out of observed market option prices via BSM; reflects expected future turbulence.
- **Intrinsic Value:** Immediate exercise value of an option (`max(S - K, 0)` for Calls; `max(K - S, 0)` for Puts).
- **Iron Condor:** Four-leg, risk-defined neutral strategy combining an OTM Bull Put Credit Spread and an OTM Bear Call Credit Spread.
- **IV Crush:** Sudden collapse in Implied Volatility immediately after a scheduled uncertainty event (earnings, RBI policy, election).
- **Put-Call Parity:** Model-free no-arbitrage identity linking European Call, Put, Spot, and discounted Strike prices (`C - P = S - K·e^(-rT)`).
- **Theta (`Θ`):** Rate of decline in an option's time value as one calendar day passes, holding other inputs constant.
- **Vega (`ν`):** Sensitivity of an option's price to a 1-percentage-point change in Implied Volatility.

---

**Next:** [7.3 — Portfolio Hedging & Institutional Research Report Writing](03-hedging-research-reports.md)
