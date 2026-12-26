# 5.5 — Quantitative Risk & Portfolio Math: Markowitz, VaR/CVaR, Kelly & Risk Parity

> **Part V:** Quantitative Analysis & Systematic Research  
> **Focus:** Portfolio Optimization, Capital Market Theory, Coherent Tail Risk, Optimal Sizing & Risk Budgeting  
> **PLO:** Derive Markowitz variance, compare performance ratios, measure tail risk with VaR vs. CVaR, size positions via Fractional Kelly, and allocate capital using Inverse-Volatility and Risk Parity.  
> **Prerequisites:** [5.1 — Probability & Fat Tails](01-probability-distributions-tails.md) through [5.4 — Backtesting & DSR](04-backtesting-overfitting-dsr.md).

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Compute 2-asset and `N`-asset portfolio variance (`wᵀ Σ w`), derive the **Minimum-Variance Portfolio**, and explain why naive **Markowitz Mean-Variance Optimization (MVO)** behaves as an "error maximizer."
2. Map **Capital Market Theory** (**CAL**, **CML**, **SML**, and the **Tangency Portfolio**) and calculate **Sharpe, Sortino, Treynor, Jensen's Alpha, Information Ratio, and Calmar**.
3. Contrast **Value at Risk (VaR)** (historical and parametric) against **Conditional VaR (CVaR / Expected Shortfall)** and explain why VaR is blind to extreme tail disasters.
4. Derive discrete and continuous **Kelly Criterion** sizing (`f* = (p·b - q)/b` and `f* = (μ - r_f)/σ²`) and prove why professionals trade **Fractional Kelly** (Quarter/Half Kelly).
5. Build **Inverse-Volatility** and **Risk Parity (Equal Risk Contribution)** portfolios so risk—not just rupee capital—is genuinely diversified.

---

## Concept 1: Markowitz Mean-Variance Optimization (MVO)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine balancing a see-saw carrying two wiggly puppies. If Puppy A jumps left whenever Puppy B jumps right, the board barely tilts! Harry Markowitz proved in 1952 that combining two risky assets whose wiggles are not perfectly synchronized can yield a portfolio *less volatile than the safest individual asset by itself*.

The **Efficient Frontier** is the curved menu of all portfolios that give you the highest possible return for every level of risk—no wasted risk allowed. Every portfolio sitting underneath that curve is strictly inferior.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
2-Asset Portfolio Return & Variance:
  μ_p   = w_A·μ_A + w_B·μ_B
  σ_p²  = w_A²·σ_A² + w_B²·σ_B² + 2·w_A·w_B·ρ·σ_A·σ_B

N-Asset Matrix Form:
  μ_p   = wᵀ · μ
  σ_p²  = wᵀ · Σ · w

2-Asset Minimum-Variance Weight (when ρ = 0):
  w_A*  = σ_B² / (σ_A² + σ_B²)
```

Worked example: Equities `A` (`μ_A = 12%`, `σ_A = 20%`) and Bonds `B` (`μ_B = 7%`, `σ_B = 10%`), uncorrelated (`ρ = 0.0`):
- Equal weight (`50/50`): `μ_p = 9.50%`, `σ_p = √(0.0100 + 0.0025) = 11.18%` (well below the `15.0%` average volatility!).
- Minimum-Variance Portfolio: `w_A* = 0.01 / (0.04 + 0.01) = 20%`, `w_B* = 80%`.
- `σ_MVP = √(0.0016 + 0.0064) = √0.0080 = 8.94%` — **lower volatility than 100% Bonds (`10.0%`)**, while earning higher return (`8.00%` vs `7.00%`)!

```python
from decimal import Decimal

mu_a, sig_a = Decimal("0.12"), Decimal("0.20")
mu_b, sig_b = Decimal("0.07"), Decimal("0.10")
rho = Decimal("0.00")

def port_stats(w_a: Decimal) -> tuple[Decimal, Decimal]:
    w_b = Decimal("1") - w_a
    mu_p = w_a * mu_a + w_b * mu_b
    var_p = (
        (w_a ** 2) * (sig_a ** 2)
        + (w_b ** 2) * (sig_b ** 2)
        + Decimal("2") * w_a * w_b * rho * sig_a * sig_b
    )
    return mu_p, var_p.sqrt()

w_mvp = (sig_b ** 2) / (sig_a ** 2 + sig_b ** 2)
print("50/50 (mu, vol):", [f"{x:.2%}" for x in port_stats(Decimal("0.50"))])
print(f"MVP w_A={w_mvp:.0%}, (mu, vol):", [f"{x:.2%}" for x in port_stats(w_mvp)])
# 50/50 (mu, vol): ['9.50%', '11.18%']
# MVP w_A=20%, (mu, vol): ['8.00%', '8.94%']
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **MVO is an "Error Maximizer" (Michaud 1989):** Remember Chapter 5.1—expected returns `μ` carry massive estimation error! Unconstrained MVO aggressively overweights whichever asset had lucky noisy returns in the sample and shorts its correlated twin, exploding out-of-sample. Fix this with **covariance shrinkage (Ledoit-Wolf)**, **Black-Litterman**, weight bounds, or **Risk Parity**.

---

## Concept 2: Capital Market Theory (CAL, CML, SML) & Performance Ratios

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Once you add a risk-free T-bill (`R_f`) to Markowitz's curved Efficient Frontier, you can draw a straight tangent line from `R_f` that just kisses the frontier at one single magical point: the **Tangency Portfolio** (maximum Sharpe Ratio!). That straight line is the **Capital Allocation Line (CAL)**—mixing T-bills with the Tangency Portfolio beats every other combination on Earth.

When everyone agrees on inputs, the Tangency Portfolio *is* the market index, turning the CAL into the **Capital Market Line (CML)** (pricing total risk `σ`). For individual stocks, unsystematic noise can be diversified away, so only market `β` gets paid—that line is the **Security Market Line (SML)**. Any portfolio plotting *above* the SML generated positive **Jensen's Alpha**!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
CAL / CML Slope  = Sharpe Ratio      = (R_P - R_f) / σ_P
Sortino Ratio    = (R_P - R_f) / σ_downside      [penalizes only downside vol!]
Treynor Ratio    = (R_P - R_f) / β_P             [excess return per unit of beta]
SML Benchmark    = R_f + β_P × (R_M - R_f)
Jensen's Alpha   = R_P - [ R_f + β_P × (R_M - R_f) ]
Information Ratio= (R_P - R_M) / Tracking_Error
Calmar Ratio     = CAGR / Max_Drawdown
```

Worked example: `R_f = 6%`, Market `R_M = 14%` (`σ_M = 16%`). Portfolio `P`: `R_P = 18%`, `σ_P = 20%`, downside deviation `σ_down = 12%`, `β_P = 1.25`, `TE = 8%`, `MaxDD = 15%`:
- Sharpe = `12% / 20% = 0.60` (beats Market Sharpe `0.50`).
- Sortino = `12% / 12% = 1.00`.
- Treynor = `12% / 1.25 = 0.096` (9.6% per beta unit).
- CAPM SML Expected = `6% + 1.25(8%) = 16.0%` -> **Jensen's Alpha = `18.0% - 16.0% = +2.0%`**.
- Information Ratio = `(18% - 14%) / 8% = 0.50`.
- Calmar Ratio = `18% / 15% = 1.20`.

```python
from decimal import Decimal

rf, rm = Decimal("0.06"), Decimal("0.14")
rp, sig_p, sig_down = Decimal("0.18"), Decimal("0.20"), Decimal("0.12")
beta_p, te, mdd = Decimal("1.25"), Decimal("0.08"), Decimal("0.15")

sharpe = (rp - rf) / sig_p
sortino = (rp - rf) / sig_down
treynor = (rp - rf) / beta_p
jensen_alpha = rp - (rf + beta_p * (rm - rf))
info_ratio = (rp - rm) / te
calmar = rp / mdd

print(f"Sharpe={sharpe:.2f}, Sortino={sortino:.2f}, Treynor={treynor:.3f}")
print(f"JensenAlpha={jensen_alpha:.2%}, IR={info_ratio:.2f}, Calmar={calmar:.2f}")
# Sharpe=0.60, Sortino=1.00, Treynor=0.096
# JensenAlpha=2.00%, IR=0.50, Calmar=1.20
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Sharpe punishes upside explosions:** A trend follower that jumps `+15%` in one week sees its `σ_P` spike, which *lowers* its Sharpe! **Sortino** fixes that by penalizing only negative deviations below the target return.
- **Manipulating Sharpe with illiquidity or short-vol:** Smoothed private-asset appraisals or selling deep OTM options artificially compress `σ_P`, manufacturing a fake Sharpe of `3.0` until one tail event erases the fund.

---

## Concept 3: Tail-Risk Measurement — VaR vs. CVaR (Expected Shortfall)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine standing at the edge of a cliff in thick fog. **95% Value at Risk (VaR)** tells you: "19 out of 20 days, you won't lose more than ₹40,000." Sounds comforting—until you ask: *"What happens on that 20th day when we DO step over the edge?"*

VaR shrugs! Whether the cliff drop beyond ₹40,000 is ₹41,000 or ₹40,00,000 bankruptcy, 95% VaR reports the exact same number! **Conditional VaR (CVaR / Expected Shortfall)** leans over the cliff and measures the **average loss across all the worst 5% (or 10%) disaster days**. That is why modern Basel banking rules and Tantra's risk philosophy treat CVaR as strictly superior to VaR.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Parametric Normal VaR (at confidence α, e.g. 95% -> z = 1.6449):
  VaR_α  = -(μ - z_α · σ)

Historical VaR_α (discrete tail cutoff k = floor((1 - α) × N)):
  VaR_α  = -r_(k)                        [k-th worst sorted return]

Historical CVaR_α (Expected Shortfall):
  CVaR_α = -(1 / k) × Σ_{i=1..k} r_(i)   [average of the k worst tail losses]
```

Worked 20-day sample at `90%` confidence (`k = 2` worst days = `[-12.0%, -4.0%]`) on a ₹10,00,000 portfolio:
- 90% Historical **VaR** = `4.00%` (₹40,000).
- 90% Historical **CVaR** = `(12.0% + 4.0%) / 2 = 8.00%` (**₹80,000 — double the VaR!**).

```python
from decimal import Decimal

sorted_rets = [
    Decimal("-0.120"), Decimal("-0.040"), Decimal("-0.025"), Decimal("-0.020"),
    Decimal("-0.015"), Decimal("-0.010"), Decimal("-0.008"), Decimal("-0.005"),
    Decimal("-0.003"), Decimal("-0.001"), Decimal("0.001"), Decimal("0.003"),
    Decimal("0.005"), Decimal("0.007"), Decimal("0.009"), Decimal("0.011"),
    Decimal("0.013"), Decimal("0.015"), Decimal("0.018"), Decimal("0.020"),
]
capital = Decimal("1000000")
tail_k = 2  # worst 10% of 20 observations (90% confidence)

hist_var = -sorted_rets[tail_k - 1]
hist_cvar = -(sum(sorted_rets[:tail_k]) / Decimal(tail_k))

print(f"90% VaR ={hist_var:.2%} (INR {hist_var * capital:,.0f})")
print(f"90% CVaR={hist_cvar:.2%} (INR {hist_cvar * capital:,.0f})")
# 90% VaR =4.00% (INR 40,000)
# 90% CVaR=8.00% (INR 80,000)
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **VaR fails subadditivity:** Artzner et al. (1999) proved you can combine two risky default bonds and get a *higher* VaR than the sum of their individual VaRs—perversely penalizing diversification! **CVaR is a coherent risk measure** (always subadditive and convex, making it directly optimizable).
- **Gaming VaR:** Unscrupulous desks can sell deep OTM options that lose money only 3% of the time—invisible to 95% VaR, yet catastrophic under 95% CVaR!

---

## Concept 4: Optimal Position Sizing — Kelly Criterion & Fractional Kelly

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a biased coin that lands heads 55% of the time and pays ₹1.50 for every ₹1.00 you bet. If you bet 0% of your money, you stay broke forever. If you bet 100% of your money every flip, the very first tails wipes you out to ₹0 permanently! Somewhere in between sits the speed-limit sweet spot that maximizes your long-term compounding rate.

John Kelly (1956) derived that exact sweet spot (`f*`). Now here is the institutional secret: **almost no professional desk trades Full Kelly (`1.0 × f*`)!** Why? Cutting your bet in half (**Half Kelly**) gives up only **25%** of your maximum growth rate while slashing portfolio variance by **75%**—and protects you from blowing up when your estimated edge (`μ`) turns out slightly optimistic!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Discrete Binary Kelly:
  f* = (p · b - q) / b = p - (q / b)
  where p = win probability, q = 1 - p, b = avg_win / avg_loss

Continuous Asset Kelly:
  f* = (μ - r_f) / σ²

Expected Geometric (Log) Growth Rate at Leverage f:
  g(f) = r_f + f·(μ - r_f) - (1 / 2)·f²·σ²

Key Properties:
  At f = f*    : Maximum growth g* = r_f + (1/2)·SR²
  At f = f*/2  : 75% of max excess growth, 25% of variance (Half the vol!)
  At f = 2·f*  : ZERO excess growth (and guaranteed ruin for f > 2·f*!)
```

Worked examples:
1. Discrete bet (`p = 0.55`, `q = 0.45`, `b = 1.50`): `f* = (0.55 × 1.50 - 0.45) / 1.50 = 25.0%`. Half-Kelly = `12.5%`, Quarter-Kelly = `6.25%`.
2. Continuous strategy (`μ - r_f = 12%`, `σ = 20%`, `σ² = 0.04`):
   - Full Kelly `f* = 0.12 / 0.04 = 3.00×` leverage -> excess log growth `18.0%`, vol `60.0%`!
   - Half Kelly `f = 1.50×` -> excess log growth `13.5%` (75% of max!), vol `30.0%`!
   - Double Kelly `f = 6.00×` -> excess log growth `0.00%` with `120.0%` vol!

```python
from decimal import Decimal

p, b = Decimal("0.55"), Decimal("1.50")
q = Decimal("1") - p
f_discrete = (p * b - q) / b

mu_ex, sigma = Decimal("0.12"), Decimal("0.20")
f_cont = mu_ex / (sigma ** 2)

def excess_growth(f: Decimal) -> Decimal:
    return f * mu_ex - Decimal("0.5") * (f ** 2) * (sigma ** 2)

print(f"Discrete Kelly={f_discrete:.2%}, HalfKelly={f_discrete / Decimal('2'):.2%}")
print(f"Cont Full f*={f_cont:.2f} -> g={excess_growth(f_cont):.2%}")
print(f"Cont Half f ={f_cont / Decimal('2'):.2f} -> g={excess_growth(f_cont / Decimal('2')):.2%}")
print(f"Cont 2x   f ={f_cont * Decimal('2'):.2f} -> g={excess_growth(f_cont * Decimal('2')):.2%}")
# Discrete Kelly=25.00%, HalfKelly=12.50%
# Cont Full f*=3.00 -> g=18.00%
# Cont Half f =1.50 -> g=13.50%
# Cont 2x   f =6.00 -> g=0.00%
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Over-betting is fatal:** Notice the deadly asymmetry of `g(f)`—under-betting by 50% (Half Kelly) still gives 75% of optimal growth, whereas over-betting by 2× destroys 100% of your growth! Because true `μ` is always uncertain (Chapter 5.1), Full Kelly based on noisy backtest `μ` silently becomes Double Kelly in live markets. Use Quarter-to-Half Kelly!

---

## Concept 5: Inverse-Volatility & Risk Parity (Equal Risk Contribution)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A classic "balanced" **60/40 portfolio** (60% Equities, 40% Bonds) sounds diversified—until you look under the hood! Equities jump around 4× more violently than bonds (`20%` vs `5%` vol). Putting 60% of your rupees in equities means **97.3% of your portfolio's risk comes from equities**! Calling it "60/40 balanced" is like putting a tiger and a housecat in the same cage and claiming each controls half the room.

**Risk Parity** flips the question: instead of equalizing *rupees*, equalize **risk contribution**! Give smaller weight to volatile tigers (Equities) and larger weight to calm housecats (Bonds/Gold), so every asset class contributes the exact same slice of total portfolio volatility.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Marginal Risk Contribution (MRC) & Risk Contribution (RC):
  MRC_i = (Σ · w)_i / σ_p
  RC_i  = w_i × MRC_i         where Σ_i RC_i = σ_p

Equal Risk Contribution (Risk Parity) Condition:
  RC_1 = RC_2 = ... = RC_N = σ_p / N

Special Case (Uncorrelated Assets ρ = 0): Inverse-Volatility = Exact Risk Parity!
  w_i = (1 / σ_i) / Σ_j (1 / σ_j)
```

Worked comparison (Equities `σ_E = 20%`, Bonds `σ_B = 5%`, `ρ = 0`):
- **60/40 Capital Portfolio:** Equity variance share = `(0.60² × 0.04) / 0.0148 = 97.30%`, Bond variance share = `2.70%`!
- **Inverse-Volatility / Risk Parity:** `1/0.20 = 5`, `1/0.05 = 20` -> `w_E = 5/25 = 20%`, `w_B = 20/25 = 80%`.
- Equity variance contribution = `(0.20² × 0.04) = 0.0016`; Bond variance contribution = `(0.80² × 0.0025) = 0.0016` -> **50.0% / 50.0% EXACT!**

```python
from decimal import Decimal

sig_e, sig_b = Decimal("0.20"), Decimal("0.05")

# 60/40 risk share (uncorrelated)
v60_e = (Decimal("0.60") ** 2) * (sig_e ** 2)
v60_b = (Decimal("0.40") ** 2) * (sig_b ** 2)
rc60_e = v60_e / (v60_e + v60_b)

# Inverse-volatility weights
inv_e, inv_b = Decimal("1") / sig_e, Decimal("1") / sig_b
w_e = inv_e / (inv_e + inv_b)
w_b = inv_b / (inv_e + inv_b)
vrp_e = (w_e ** 2) * (sig_e ** 2)
vrp_b = (w_b ** 2) * (sig_b ** 2)
rcrp_e = vrp_e / (vrp_e + vrp_b)

print(f"60/40 Equity Risk Share = {rc60_e:.2%}")
print(f"RiskParity Weights=({w_e:.0%}, {w_b:.0%}), Equity Risk Share={rcrp_e:.2%}")
# 60/40 Equity Risk Share = 97.30%
# RiskParity Weights=(20%, 80%), Equity Risk Share=50.00%
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Leverage & rate-shock vulnerability:** Because Risk Parity holds large bond allocations (`~80%`) to match equity risk, achieving equity-like target returns often requires levering the portfolio. During an inflation shock (like 2022) when *both* equities and bonds sell off together (`ρ` flips from `-0.3` to `+0.7`), levered Risk Parity takes a painful double hit unless inflation hedges (commodities, TIPS, trend) are included.

---

## Step 4: The Feynman Blank-Page Checkpoint

Teach these four pillars from memory on a blank page:

1. Why does naive Markowitz MVO frequently underperform simple `1/N` or Inverse-Volatility portfolios out-of-sample?
2. Sketch the difference between 95% VaR and 95% CVaR on a fat-tailed loss distribution. Why is VaR blind to tail disasters?
3. Prove intuitively why Half Kelly (`f*/2`) is vastly preferred over Full Kelly (`f*`) in real trading.
4. Why does a traditional 60/40 stock/bond portfolio actually carry ~97% equity risk?

```text
ALPHA SIGNALS & RISK INPUTS (μ, Σ, Tail Losses)
       │
       ├──► PORTFOLIO CONSTRUCTION
       │      ├── Markowitz MVO (wᵀΣw) ──► Sensitive to noisy μ!
       │      └── Inverse-Vol / Risk Parity (RC_i = σ_p / N) ──► Robust to μ error!
       │
       ├──► POSITION SIZING
       │      └── Fractional Kelly (0.25× to 0.50× f*) ──► Cuts variance 75%, keeps 75% growth
       │
       └──► TAIL RISK & EVALUATION GATES
              ├── Pre-Trade Risk: CVaR (Coherent Expected Shortfall)
              └── Post-Trade Audit: Sharpe, Sortino, Jensen's α, IR, Calmar
```

---

## Tantra Verification Lab

### Lab Goal

Build an Inverse-Volatility rebalanced portfolio with `tantra.portfolio_strategy` (`InverseVolatility`, `DriftBand`, `build_portfolio_strategy`, `NamedUniverse`) and solve a `2 × 2` linear portfolio system via `tantra.quant.solve_linear_system` in exact `Decimal`.

### Code

```python
from decimal import Decimal
from tantra.portfolio_strategy import (
    DriftBand,
    InverseVolatility,
    NamedUniverse,
    TopN,
    build_portfolio_strategy,
    low_volatility,
)
from tantra.quant import solve_linear_system

# 1. Declarative Inverse-Volatility strategy with drift-band rebalancing
risk_parity_strat = build_portfolio_strategy(
    name="tantra_inv_vol_drift5",
    universe=NamedUniverse("NIFTY50"),
    rebalance=DriftBand(Decimal("0.05")),
    signals=[low_volatility(lookback=63)],
    selection=TopN(15),
    weighting=InverseVolatility(lookback=63),
)
print(f"Built strategy: {risk_parity_strat}")

# 2. Solve unconstrained Tangency direction Σ · z = (μ - r_f) via solve_linear_system
#    Asset A: vol=20%, excess=6%; Asset B: vol=10%, excess=3%; cov=0.004 (rho=0.20)
sigma_matrix = [
    [Decimal("0.040"), Decimal("0.004")],
    [Decimal("0.004"), Decimal("0.010")],
]
excess_mu = [Decimal("0.060"), Decimal("0.030")]

raw_z = solve_linear_system(sigma_matrix, excess_mu)
total_z = sum(raw_z)
tangency_weights = [z / total_z for z in raw_z]

print("Tangency Weights:", [f"{w:.2%}" for w in tangency_weights])
# Exact solve: z_A = 1.25, z_B = 2.50 -> w_A = 33.33%, w_B = 66.67%
```

Run the production Tantra portfolio allocation, risk parity, and optimization scripts:
- `python tantra-examples/examples/12_portfolio_allocation.py`
- `python tantra-examples/examples/stocksharp/05_risk_parity.py`
- `python tantra-examples/examples/mutual_funds/04_portfolio_optimization.py`

### Expected Output

- Declarative `InverseVolatility` portfolio strategy constructed with 5% drift-band rebalancing.
- `solve_linear_system` yields exact `Decimal` Tangency Portfolio weights `33.33%` Asset A and `66.67%` Asset B (verified: `0.04(1.25) + 0.004(2.50) = 0.05 + 0.01 = 0.06`, `0.004(1.25) + 0.01(2.50) = 0.005 + 0.025 = 0.03`!).

### Perturbation Challenge

Perturb Asset A's excess return `excess_mu[0]` from `Decimal("0.060")` to `Decimal("0.070")` (+1% noise) and watch how violently Markowitz `tangency_weights` shift compared to `InverseVolatility` weights (which shift `0.00%` because they ignore noisy `μ`!).

### Hand-in Checklist

- [ ] Executed `12_portfolio_allocation.py`, `05_risk_parity.py`, and `04_portfolio_optimization.py`.
- [ ] Verified exact `Decimal` Tangency solution (`Σ · z = μ - r_f`).
- [ ] Demonstrated MVO sensitivity to `+1%` return estimation error.

---

## Practice Problems

1. **2-Asset Portfolio Volatility:** Asset X (`σ = 30%`) and Asset Y (`σ = 10%`) have correlation `ρ = 0.0`. Compute portfolio volatility for a `50/50` split and find the exact Minimum-Variance weight `w_X*`.
2. **Performance Ratios:** With `R_f = 5%` and `R_M = 13%`, a fund returns `17%` with `σ = 16%`, `σ_down = 10%`, `β = 1.25`, and `MaxDD = 10%`. Compute Sharpe, Sortino, Jensen's Alpha, and Calmar.
3. **VaR vs. CVaR:** Out of 100 daily returns, the 5 worst returns are `[-9%, -7%, -5%, -4%, -3%]`. What are the 95% Historical VaR and 95% Historical CVaR?
4. **Discrete Kelly:** A trading setup wins 60% of the time (`p = 0.60`), making ₹2 when right and losing ₹1 when wrong (`b = 2.0`). Compute Full Kelly `f*` and Quarter Kelly `f*/4`.
5. **Continuous Kelly Trap:** A strategy has excess return `μ - r_f = 10%` and volatility `σ = 25%`. Compute Full Kelly leverage `f*` and verify the excess log growth rate `g(f)` at `f = 2 × f*`.
6. **Inverse-Volatility Weights:** Three uncorrelated asset classes have annualized volatilities `24%`, `12%`, and `8%`. Compute exact Inverse-Volatility weights summing to `100%`.

### Solutions

1. `50/50`: `σ_p = √(0.25 × 0.09 + 0.25 × 0.01) = √0.025 = 15.81%`. MVP: `w_X* = 0.01 / (0.09 + 0.01) = 10.0%` (`90.0%` in Y).
2. Sharpe `= (17% - 5%) / 16% = 0.75`. Sortino `= 12% / 10% = 1.20`. SML expected `= 5% + 1.25(8%) = 15%` -> Jensen's Alpha `= +2.0%`. Calmar `= 17% / 10% = 1.70`.
3. 95% Historical VaR (5th worst cutoff) `= 3.00%`. 95% Historical CVaR `= (9 + 7 + 5 + 4 + 3) / 5 = 5.60%`.
4. `f* = (0.60 × 2.0 - 0.40) / 2.0 = 0.80 / 2.0 = 40.0%`. Quarter Kelly `= 10.0%`.
5. `σ² = 0.0625`, `f* = 0.10 / 0.0625 = 1.60×`. At `2f* = 3.20×`: `g = 3.20(0.10) - 0.5(10.24)(0.0625) = 0.32 - 0.32 = 0.00%`!
6. Inverse vols: `1/0.24 = 4.1667`, `1/0.12 = 8.3333`, `1/0.08 = 12.5000` (ratio `1 : 2 : 3`, sum `6`). Weights = **`16.67%`, `33.33%`, `50.00%`**.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| --- | --- | --- | --- | --- | --- |
| 1. Why is unconstrained Markowitz MVO called an "error maximizer"? | It divides by zero | It amplifies tiny estimation errors in expected returns `μ` into extreme weights | It ignores asset correlations | It always allocates 100% to cash | B |
| 2. Which line in Capital Market Theory prices individual securities using systematic beta `β`? | Capital Allocation Line (CAL) | Capital Market Line (CML) | Security Market Line (SML) | Underwater Line | C |
| 3. Which performance ratio penalizes ONLY downside volatility? | Sharpe Ratio | Sortino Ratio | Treynor Ratio | Information Ratio | B |
| 4. Why is CVaR (Expected Shortfall) considered superior to VaR for tail risk? | CVaR is always smaller than VaR | CVaR averages losses beyond the cutoff and satisfies subadditivity | CVaR requires no historical data | CVaR ignores fat tails | B |
| 5. Trading Half Kelly (`f*/2`) instead of Full Kelly (`f*`) retains what fraction of maximum geometric excess growth while cutting variance by 75%? | 25% | 50% | 75% | 100% | C |
| 6. Over-betting at `2 × f*` (Double Kelly) produces what expected geometric excess growth rate? | Double the optimal growth | Half the optimal growth | Zero excess growth (and ruin beyond `2f*`) | Infinite growth | C |
| 7. When assets are uncorrelated (`ρ = 0`), Risk Parity (Equal Risk Contribution) reduces exactly to: | Equal rupee weighting (`1/N`) | Inverse-Volatility weighting (`w_i ∝ 1/σ_i`) | Market-cap weighting | Full Kelly | B |

---

## Glossary

- **Capital Allocation Line (CAL)**: Straight risk-return frontier combining the risk-free asset with a risky portfolio.
- **Capital Market Line (CML)**: Special CAL passing through the market portfolio on the Efficient Frontier.
- **Conditional VaR (CVaR / Expected Shortfall)**: Expected loss given that loss exceeds the VaR threshold; a coherent tail-risk measure.
- **Efficient Frontier**: Set of portfolios delivering the maximum expected return for each level of portfolio volatility.
- **Fractional Kelly**: Betting a fixed fraction (typically `0.25×` to `0.50×`) of Full Kelly `f*` to slash drawdown variance and guard against estimation error.
- **Inverse-Volatility Weighting**: Allocating capital proportional to `1 / σ_i`, equalizing risk contributions when correlations are zero.
- **Jensen's Alpha**: Realized portfolio return minus its CAPM expected return (`R_P - [R_f + β_P(R_M - R_f)]`).
- **Kelly Criterion**: Optimal position size maximizing long-run expected logarithmic wealth growth.
- **Risk Parity (ERC)**: Portfolio allocation where every asset contributes an equal share of total portfolio volatility.
- **Security Market Line (SML)**: CAPM pricing line plotting expected return against systematic risk (`β`).
- **Sortino Ratio**: Excess return divided by downside deviation below a target return.
- **Value at Risk (VaR)**: Loss threshold exceeded with a fixed small probability (e.g., 5%) over a set horizon.

---

**Next:** [6.1 — ITPM Foundations: Retail Traps vs. Institutional Edge & Expectancy](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md)
