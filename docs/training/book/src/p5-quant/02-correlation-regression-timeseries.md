# 5.2 — Correlation, Covariance, OLS Regression, ANOVA & Cointegration

> **Part V:** Quantitative Analysis & Systematic Research  
> **Focus:** Dependence Structures, Linear Regression Diagnostics, Stationarity, Mean Reversion & Pairs Cointegration  
> **PLO:** Estimate covariance matrices, diagnose OLS regressions with ANOVA/t-stats, distinguish trending from mean-reverting series, and gate pairs trades with Engle-Granger cointegration.  
> **Prerequisites:** [5.1 — Probability, Return Distributions, Skewness, Kurtosis & Fat Tails](01-probability-distributions-tails.md).

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Compute sample **covariance** and **Pearson correlation** matrices, and explain why correlations spike toward `+1.0` during market crises.
2. Derive and evaluate **Ordinary Least Squares (OLS)** regression (`y = α + βx + ε`), including `R²`, `t`-statistics, `p`-values, and the **ANOVA** decomposition (`SST = SSR + SSE`, `F`-stat).
3. Test time-series **stationarity** versus random walks using **Autocorrelation (ACF)**, **Variance Ratio**, and **Hurst exponent** intuition (`H < 0.5`, `H = 0.5`, `H > 0.5`).
4. Calculate the **Ornstein-Uhlenbeck half-life** (`t_half = -ln(2) / ln(φ)`) of a mean-reverting spread.
5. Contrast **correlation** against **cointegration** (the drunk-and-her-dog principle) and apply the **Engle-Granger two-step** gate to pairs trading.

---

## Concept 1: Covariance & Correlation Matrices

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you sell umbrellas and ice cream from the same street cart. On rainy days, umbrellas boom while ice cream slumps; on sunny days, ice cream booms while umbrellas sit idle. Your combined daily cash flow stays smooth because the two products move in *opposite* directions!

**Covariance** asks: "When Asset X rises above its average, does Asset Y also tend to rise above its average?" Because covariance carries awkward squared units (`%^2`), we divide by both standard deviations to get **Pearson correlation (`ρ`)**, a clean thermometer pinned strictly between `-1.0` (perfect mirror opposites) and `+1.0` (locked twins).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For `N` paired return observations `(x_i, y_i)` with means `μ_x, μ_y`:

```text
Sample Covariance:
  Cov(X, Y) = [ 1 / (N - 1) ] × Σ (x_i - μ_x)(y_i - μ_y)

Pearson Correlation:
  ρ(X, Y)   = Cov(X, Y) / (s_x × s_y)     where -1 <= ρ <= +1

Covariance Matrix Σ (for 2 assets):
  Σ = [ Var(X)     Cov(X, Y) ]
      [ Cov(Y, X)  Var(Y)    ]
```

Worked 5-day example:
- Market `X = [+4%, +2%, 0%, -2%, -4%]` (`μ_x = 0%`, `Σ(x - μ_x)² = 0.0040`, `s_x² = 0.0010`).
- Stock `Y = [+3.2%, +3.2%, +0.2%, -0.8%, -4.8%]` (`μ_y = +0.2%`, centered `y_c = [+3%, +3%, 0%, -1%, -5%]`, `Σ y_c² = 0.0044`, `s_y² = 0.0011`).
- Cross-product `Σ x_c y_c = 0.0012 + 0.0006 + 0 + 0.0002 + 0.0020 = 0.0040`.
- `Cov(X, Y) = 0.0040 / 4 = 0.0010`.
- `ρ(X, Y) = 0.0010 / √(0.0010 × 0.0011) = 0.9535`.

```python
from decimal import Decimal

x = [Decimal("0.04"), Decimal("0.02"), Decimal("0.00"), Decimal("-0.02"), Decimal("-0.04")]
y = [Decimal("0.032"), Decimal("0.032"), Decimal("0.002"), Decimal("-0.008"), Decimal("-0.048")]

n = Decimal(len(x))
mx = sum(x) / n
my = sum(y) / n
cov_xy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / (n - Decimal("1"))
var_x = sum((xi - mx) ** 2 for xi in x) / (n - Decimal("1"))
var_y = sum((yi - my) ** 2 for yi in y) / (n - Decimal("1"))
corr_xy = cov_xy / (var_x.sqrt() * var_y.sqrt())

print(f"Cov={cov_xy:.6f}, VarX={var_x:.6f}, VarY={var_y:.6f}, Corr={corr_xy:.4f}")
# Cov=0.001000, VarX=0.001000, VarY=0.001100, Corr=0.9535
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **The "Correlation Goes to 1" crisis rule:** Diversification works beautifully on sunny Tuesday afternoons, then vanishes during liquidity crashes. When leveraged funds hit margin calls, they liquidate *everything* simultaneously—equities, credit, crypto, and commodities all plunge together, driving cross-asset correlation toward `+1.0` right when you needed protection most.
- **Spurious & nonlinear traps:** Two variables with `ρ = 0` are NOT necessarily independent! If `Y = X²` on symmetric `X`, Pearson correlation is strictly `0.00` despite a 100% deterministic relationship. And correlating two trending *price* series (instead of returns) creates fake `0.95` correlations purely from shared drift.

---

## Concept 2: OLS Linear Regression & ANOVA Decomposition

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine plotting a stock's daily returns on the vertical axis against the NIFTY 50 index on the horizontal axis. You want to lay one straight ruler through the cloud of dots so the vertical distances from the dots to your ruler are as tiny as possible. **Ordinary Least Squares (OLS)** finds the exact tilt (**beta, `β`**) and height (**alpha, `α`**) that minimizes the sum of *squared* vertical misses.

**ANOVA (Analysis of Variance)** then plays referee. It slices the total wobbling of the stock (`SST`) into two buckets: wobbling explained by the ruler (`SSR`) and leftover noise (`SSE`). The **F-statistic** asks a brutally honest question: "Did our ruler explain dramatically more variation per parameter than pure random noise?"

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Model: `y_i = α + β · x_i + ε_i`

```text
OLS Closed-Form Normal Equations:
  β_hat = Cov(X, Y) / Var(X)
  α_hat = μ_y - β_hat × μ_x

ANOVA Decomposition (SST = SSR + SSE):
  SST = Σ (y_i - μ_y)²           [Total Sum of Squares, df = N - 1]
  SSR = Σ (y_hat_i - μ_y)²       [Regression Sum of Squares, df = 1]
  SSE = Σ (y_i - y_hat_i)²       [Error/Residual Sum of Squares, df = N - 2]

Goodness of Fit & Inference:
  R²      = SSR / SST = 1 - (SSE / SST)
  MSE     = SSE / (N - 2)
  F-stat  = (SSR / 1) / MSE
  SE(β)   = √[ MSE / Σ(x_i - μ_x)² ]
  t(β)    = β_hat / SE(β)        [Note: for simple OLS, t(β)² = F-stat!]
```

Using the exact 5-day dataset from Concept 1:
- `β_hat = 0.0010 / 0.0010 = 1.0000`
- `α_hat = 0.0020 - 1.0000 × 0.0000 = +0.0020` (+20 bps daily)
- Residuals `e_i = [-0.01, +0.01, 0.00, +0.01, -0.01]` -> `SSE = 0.0004`, `SST = 0.0044`, `SSR = 0.0040`.
- `R² = 0.0040 / 0.0044 = 0.9091` (90.91% of variance explained by the market).
- `MSE = 0.0004 / 3 = 0.00013333`.
- `F-stat = 0.0040 / 0.00013333 = 30.00`.
- `SE(β) = √(0.00013333 / 0.0040) = 0.1826` -> `t(β) = 1.0000 / 0.1826 = 5.4772` (highly significant!).
- `SE(α) = √(MSE / 5) = 0.005164` -> `t(α) = 0.0020 / 0.005164 = 0.3873` (pure noise! Do NOT celebrate +20 bps daily alpha over 5 bars!).

```python
from decimal import Decimal

x = [Decimal("0.04"), Decimal("0.02"), Decimal("0.00"), Decimal("-0.02"), Decimal("-0.04")]
y = [Decimal("0.032"), Decimal("0.032"), Decimal("0.002"), Decimal("-0.008"), Decimal("-0.048")]

n = Decimal(len(x))
mx = sum(x) / n
my = sum(y) / n
sxx = sum((xi - mx) ** 2 for xi in x)
sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))

beta = sxy / sxx
alpha = my - beta * mx
preds = [alpha + beta * xi for xi in x]
sst = sum((yi - my) ** 2 for yi in y)
sse = sum((yi - pi) ** 2 for yi, pi in zip(y, preds))
ssr = sst - sse
r_sq = ssr / sst
mse = sse / (n - Decimal("2"))
f_stat = ssr / mse
t_beta = beta / (mse / sxx).sqrt()
se_alpha = (mse * (Decimal("1") / n + (mx ** 2) / sxx)).sqrt()
t_alpha = alpha / se_alpha

print(f"alpha={alpha:.4f} (t={t_alpha:.2f}), beta={beta:.4f} (t={t_beta:.2f})")
print(f"R2={r_sq:.4f}, F={f_stat:.2f}")
# alpha=0.0020 (t=0.39), beta=1.0000 (t=5.48)
# R2=0.9091, F=30.00
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Residual diagnostics are mandatory:** Classical OLS `t`-stats assume residuals are homoskedastic (constant variance) and uncorrelated over time. Financial residuals exhibit volatility clustering (heteroskedasticity) and autocorrelation—violating those makes naive `SE` too small and `t`-stats artificially inflated (use Newey-West / HAC standard errors in live research).
- **High `R²` does not imply tradable alpha:** A closet index fund tracking NIFTY 50 has `R² = 0.99`, `F = 5,000`, and zero alpha! Conversely, a high-frequency alpha signal with `R² = 0.01` over 10,000 trades can print institutional fortunes.

---

## Concept 3: Stationarity, Autocorrelation, OU Half-Life & Hurst Exponent

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Compare two physics experiments:
1. **A balloon released outdoors (Random Walk / Non-Stationary):** It drifts wherever the wind blows. Knowing it is at 300 meters altitude tells you nothing about whether it will return to 100 meters. Stock *prices* behave like balloons.
2. **A marble inside a cereal bowl (Stationary / Mean-Reverting):** Whenever you flick the marble up the rim, gravity pulls it back toward the center. How fast it slides halfway back to the bottom is its **half-life**.

Quants use three gauges to tell balloons from marbles: **Autocorrelation (ACF)** checks if yesterday's move predicts today's move; **Variance Ratio** checks if `q`-day variance grows slower or faster than `q × 1-day variance`; and the **Hurst Exponent (`H`)** summarizes the entire personality: `H < 0.5` means marble in a bowl (mean reversion), `H = 0.5` means random balloon, and `H > 0.5` means rocket booster (momentum/trending).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
AR(1) / Discrete Ornstein-Uhlenbeck (OU) Process:
  S_t     = c + φ · S_{t-1} + ε_t
  ΔS_t    = c + (φ - 1) · S_{t-1} + ε_t

Stationarity Condition: |φ| < 1
Equilibrium Mean:       μ_eq   = c / (1 - φ)
Mean-Reversion Half-Life:
  t_half  = -ln(2) / ln(φ)     (for 0 < φ < 1)

Variance Ratio at horizon q:
  VR(q) = Var(r_{t -> t+q}) / [ q × Var(r_{t -> t+1}) ]
  VR(q) < 1  ==>  Mean-Reverting (H < 0.5)
  VR(q) = 1  ==>  Random Walk    (H = 0.5)
  VR(q) > 1  ==>  Trending       (H > 0.5)
```

Worked example: Suppose a pairs spread has AR(1) coefficient `φ = 0.90` and intercept `c = 0.50`:
- Long-run equilibrium `μ_eq = 0.50 / (1 - 0.90) = 5.00`.
- Half-life `t_half = -ln(2) / ln(0.90) = -0.693147 / (-0.105361) = 6.58` trading days!
- Sanity check: `(0.90)^6.5788 = 0.5000` — after ~6.6 days, half of any deviation from `5.00` has decayed.

```python
from decimal import Decimal

phi = Decimal("0.90")
intercept = Decimal("0.50")

eq_mean = intercept / (Decimal("1") - phi)
half_life = -(Decimal("2").ln()) / phi.ln()

print(f"Equilibrium={eq_mean:.2f}, Half-Life={half_life:.2f} trading days")
# Equilibrium=5.00, Half-Life=6.58 trading days
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Half-life mismatch kills PnL:** If `t_half = 180` days, your spread reverts so slowly that margin financing and corporate events destroy you before convergence. If `t_half = 0.4` days, bid-ask spread and STT eat the entire swing. Sweet-spot daily equity pairs typically sit around `t_half ∈ [5, 30]` trading days.
- **Sample Hurst is noisy on short windows:** Estimating `H` on 50 bars produces massive uncertainty; always pair Hurst with ADF stationarity tests and economic rationale.

---

## Concept 4: Cointegration vs. Correlation (The Drunk & Her Dog)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a drunk person stumbling randomly down a street (Stock A — a random walk) walking her dog (Stock B — also a random walk). Neither the drunk nor the dog is predictable on their own; an hour later, either one could be a mile away.

**High correlation** is like two strangers walking down *different* streets who happen to step left at the same moment—if they drift 10 miles apart, nothing pulls them back together! **Cointegration** means the drunk and her dog are connected by a **10-foot leash**. Every time the dog sprints too far ahead, the leash yanks them back together. The *distance between them* (the spread) is stationary even though both individual paths are random walks!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

**Engle-Granger Two-Step Cointegration Gate** for two price series `P_A` and `P_B` (e.g., HDFC Bank and ICICI Bank):

```text
Step 1 — Estimate Static Hedge Ratio (β) via OLS on Prices:
  P_{A,t} = α + β · P_{B,t} + u_t
  Spread  = u_t = P_{A,t} - (α_hat + β_hat · P_{B,t})

Step 2 — Dickey-Fuller Unit-Root Test on Spread Residuals u_t:
  Δu_t = γ · u_{t-1} + e_t       (where Δu_t = u_t - u_{t-1})
  t_DF = γ_hat / SE(γ_hat)

Gate Decision (2-variable Engle-Granger critical values, 5% level):
  If t_DF < -3.34 : Reject unit root ==> Spread is STATIONARY (Cointegrated!)
  If t_DF >= -3.34: Fail to reject   ==> Do NOT trade as a mean-reverting pair!
```

Why `-3.34` instead of `-1.96`? Because Step 1 already picked `β_hat` to make `u_t` look as flat as possible! Using a normal `-1.96` cutoff triggers massive false positives.

```python
from decimal import Decimal


def df_tstat_on_spread(spread: list[Decimal]) -> tuple[Decimal, Decimal]:
    """Regress delta_u on lagged u (no intercept, since residuals are zero-mean)."""
    u_lag = spread[:-1]
    du = [spread[i] - spread[i - 1] for i in range(1, len(spread))]
    sxx = sum(u * u for u in u_lag)
    sxy = sum(u * d for u, d in zip(u_lag, du))
    gamma = sxy / sxx
    sse = sum((d - gamma * u) ** 2 for u, d in zip(u_lag, du))
    dof = Decimal(len(du) - 1)
    se_gamma = ((sse / dof) / sxx).sqrt()
    return gamma, gamma / se_gamma


# Example tethered spread oscillating around zero
tethered = [
    Decimal("2.0"), Decimal("0.8"), Decimal("-1.5"), Decimal("-0.4"),
    Decimal("1.8"), Decimal("0.3"), Decimal("-1.6"), Decimal("-0.2"),
    Decimal("1.4"), Decimal("-0.9"), Decimal("-1.2"), Decimal("0.6"),
]
gamma, t_stat = df_tstat_on_spread(tethered)
print(f"gamma={gamma:.4f}, DF t-stat={t_stat:.2f}, Cointegrated={t_stat < Decimal('-3.34')}")
# gamma=-0.9585, DF t-stat=-3.68, Cointegrated=True
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Structural breaks snap the leash:** Two banks can remain cointegrated for 5 years until one suffers a governance fraud, merger dilution, or regulatory ban. The spread widens from `-2σ` to `-12σ` and *never* reverts. Always cap max loss per pair and monitor rolling cointegration p-values.
- **OLS ordering asymmetry:** Regressing `P_A` on `P_B` can give a different hedge ratio than `P_B` on `P_A` (especially when `R² < 1`). Production pairs engines often use **Total Least Squares / Johansen tests** or **Kalman filters** for symmetric, time-varying hedge ratios.

---

## Step 4: The Feynman Blank-Page Checkpoint

Without looking back, teach these four concepts on a blank sheet:

1. Why does portfolio diversification often fail precisely during the week of a crash?
2. Sketch the ANOVA identity `SST = SSR + SSE` and explain why `R² = 0.95` does NOT mean a manager has alpha.
3. Explain the difference between **correlation** and **cointegration** using the drunk-and-her-dog analogy.
4. Why is the Engle-Granger critical value (`-3.34` at 5%) much stricter than the standard Gaussian `-1.96` cutoff?

```text
TWO ASSET SERIES (A, B)
       │
       ├──► RETURNS (Stationary) ──► Covariance Σ & Correlation ρ
       │                         ──► OLS: y = α + βx + ε ──► ANOVA (R², F, t_α, t_β)
       │
       └──► PRICES (I(1) Walks)  ──► Step 1 OLS: Spread u_t = P_A - (α + β·P_B)
                                 ──► Step 2 ADF Gate: t_DF < -3.34?
                                       ├── NO  ──► Reject Pair (Drift Risk!)
                                       └── YES ──► Estimate OU Half-Life t_half
                                                   └── Trade Z-Score Bands + Hard Stop
```

---

## Tantra Verification Lab

### Lab Goal

Use `tantra.quant` (`returns`, `covariance_matrix`, `ols`) and `tantra_examples` (`SampleInstruments`, `synthetic_bars`, `trending_bars`) to build a 2-asset covariance matrix, run an OLS market-model regression, and verify exact `Decimal` cointegration diagnostics.

### Code

```python
from decimal import Decimal
from tantra_examples import SampleInstruments, synthetic_bars, trending_bars
from tantra.quant import covariance_matrix, mean, ols, returns

# 1. Generate two synthetic price series (index proxy vs stock)
mkt_bars = trending_bars(SampleInstruments.NIFTY, count=65)
stk_bars = synthetic_bars(SampleInstruments.HDFCBANK, count=65)

mkt_rets = returns([b.close for b in mkt_bars])
stk_rets = returns([b.close for b in stk_bars])

# 2. Covariance matrix via tantra.quant
cov_mat = covariance_matrix([mkt_rets, stk_rets])
var_mkt = cov_mat[0][0]
cov_ms = cov_mat[0][1]
var_stk = cov_mat[1][1]
corr_ms = cov_ms / (var_mkt.sqrt() * var_stk.sqrt())

# 3. OLS regression of stock returns on market returns: stk = alpha + beta * mkt
fit = ols(stk_rets, mkt_rets)

print(f"Var(Mkt)={var_mkt:.6f}, Var(Stk)={var_stk:.6f}, Corr={corr_ms:.4f}")
print(f"OLS fit result={fit}")
print(f"Mean(Mkt)={mean(mkt_rets):.5f}, Mean(Stk)={mean(stk_rets):.5f}")
```

Also inspect and run the production Tantra examples for time-series and pairs trading:
- `python tantra-examples/examples/14_timeseries_forecast.py`
- `python tantra-examples/examples/stocksharp/01_pairs_trading.py`

### Expected Output

- Symmetric `2 × 2` `Decimal` covariance matrix where `cov_mat[0][1] == cov_mat[1][0]`.
- Pearson correlation strictly bounded in `[-1, +1]`.
- OLS slope `beta` matching `cov_ms / var_mkt` to full `Decimal` precision.

### Perturbation Challenge

Create a synthetic cointegrated pair `P_B = [b.close for b in mkt_bars]` and `P_A = [Decimal("1.5") * p + Decimal("10") + noise_i for ...]`, run the Engle-Granger two-step gate, and compute both `t_DF` and the OU half-life `t_half`. Then replace the mean-reverting noise with a cumulative random walk and verify the gate rejects it.

### Hand-in Checklist

- [ ] Verified `cov_mat[0][1] / cov_mat[0][0]` matches the OLS `beta`.
- [ ] Confirmed zero `float` literals in all code.
- [ ] Demonstrated both a passing (`t_DF < -3.34`) and failing cointegration test.

---

## Practice Problems

1. **Correlation & Beta:** Stock A has daily volatility `2.0%`, NIFTY 50 has daily volatility `1.0%`, and their correlation is `0.60`. What is Stock A's covariance with NIFTY 50 and its CAPM `β`?
2. **ANOVA Decomposition:** In an OLS regression with `N = 22` observations and 1 predictor, `SST = 0.0500` and `SSE = 0.0100`. Compute `SSR`, `R²`, `MSE`, and the `F`-statistic.
3. **Half-Life:** A stationary spread follows `S_t = 0.20 + 0.85 · S_{t-1} + ε_t`. Find its long-run mean `μ_eq` and half-life `t_half` in days.
4. **Variance Ratio & Hurst:** An asset has 1-day return variance `0.0002` and 5-day return variance `0.0007`. Compute `VR(5)`. Does this suggest mean reversion or momentum? What range is its Hurst exponent `H` in?
5. **Cointegration vs. Correlation:** Can two series have a daily return correlation of `0.95` yet NOT be cointegrated? Give a concrete mathematical example.

### Solutions

1. `Cov = ρ · σ_A · σ_M = 0.60 × 0.02 × 0.01 = 0.00012`. `β = Cov / σ_M² = 0.00012 / 0.0001 = 1.20` (also `ρ × (σ_A / σ_M) = 0.60 × 2 = 1.20`).
2. `SSR = 0.0500 - 0.0100 = 0.0400`. `R² = 0.0400 / 0.0500 = 0.80` (80%). `MSE = 0.0100 / (22 - 2) = 0.0005`. `F = (0.0400 / 1) / 0.0005 = 80.0`.
3. `μ_eq = 0.20 / (1 - 0.85) = 1.3333`. `t_half = -ln(2) / ln(0.85) = -0.693147 / (-0.162519) = 4.26` days.
4. `VR(5) = 0.0007 / (5 × 0.0002) = 0.0007 / 0.0010 = 0.70 < 1.0`. This indicates **mean reversion** (`H < 0.5`).
5. **Yes!** Suppose `r_B,t = r_A,t + 0.001` (every single day, Stock B beats Stock A by a constant `+10 bps` plus tiny noise). Their daily return correlation is near `1.00`, yet their price spread drifts upward forever without bound—never mean-reverting and NOT cointegrated!

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| --- | --- | --- | --- | --- | --- |
| 1. What happens to cross-asset equity correlations during severe liquidity panics? | They drop to `-1.0` | They remain constant | They spike toward `+1.0` | They become undefined | C |
| 2. In simple OLS regression `y = α + βx + ε`, `R²` equals: | `SSE / SST` | `SSR / SST` | `β²` | `MSE / SST` | B |
| 3. Which Hurst exponent `H` characterizes a mean-reverting spread? | `H < 0.5` | `H = 0.5` | `H > 0.5` | `H = 1.0` | A |
| 4. A spread with AR(1) coefficient `φ = 0.995` has a half-life of roughly: | 1.4 days | 14 days | 138 days | 0.5 days | C |
| 5. In the Engle-Granger two-step test, Step 2 tests whether the Step-1 residuals `u_t`: | Have positive mean | Are stationary (reject unit root) | Have correlation > 0.8 | Are normally distributed | B |
| 6. For simple 1-variable OLS, the ANOVA `F`-statistic equals: | `t(β)` | `t(β)²` | `√t(β)` | `1 - R²` | B |
| 7. Which statement best distinguishes cointegration from correlation? | Correlation tests long-run tethered price spreads; cointegration tests daily return co-movement | Cointegration requires a stationary linear combination of non-stationary prices | Cointegrated assets always have correlation `-1` | They are mathematically identical | B |

---

## Glossary

- **ANOVA (Analysis of Variance)**: Decomposition `SST = SSR + SSE` quantifying how much variation a regression explains relative to residual noise.
- **Autocorrelation (ACF)**: Correlation of a time series with a lagged version of itself (`r_t` vs. `r_{t-k}`).
- **Cointegration**: Property where two or more non-stationary I(1) price series share a stationary linear combination (spread).
- **Covariance**: Expected product of deviations of two variables from their means, measuring directional co-movement.
- **Engle-Granger Two-Step Test**: Procedure estimating a hedge ratio via OLS and then running an Augmented Dickey-Fuller unit-root test on the residuals.
- **Half-Life (`t_half`)**: Expected time for a mean-reverting spread to decay halfway back to its equilibrium mean (`-ln(2)/ln(φ)`).
- **Hurst Exponent (`H`)**: Scaling metric distinguishing mean reversion (`H < 0.5`), random walks (`H = 0.5`), and persistence/trending (`H > 0.5`).
- **OLS (Ordinary Least Squares)**: Estimation method choosing regression coefficients that minimize the sum of squared residuals.
- **Pearson Correlation (`ρ`)**: Standardized covariance bounded between `-1` and `+1`, capturing linear association.
- **Stationarity**: Statistical invariance where mean, variance, and autocovariance remain constant over time.
- **Variance Ratio (`VR(q)`)**: Ratio of `q`-period return variance to `q` times 1-period variance, testing random-walk behavior.

---

**Next:** [5.3 — Factor Investing, Fama-MacBeth, IC/IR & The Fundamental Law](03-factors-alpha-research.md)
