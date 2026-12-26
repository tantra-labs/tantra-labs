# 5.3 — Factor Investing, Fama-MacBeth, IC/IR & The Fundamental Law

> **Part V:** Quantitative Analysis & Systematic Research  
> **Focus:** Systematic Return Drivers, Cross-Sectional Signals, Fama-MacBeth Premia & Grinold-Kahn Active Management  
> **PLO:** Decompose stock returns into priced risk factors, engineer sector-neutral z-score signals, estimate factor premia via Fama-MacBeth, and evaluate alpha skill with IC, ICIR, and the Fundamental Law.  
> **Prerequisites:** [5.1 — Probability & Fat Tails](01-probability-distributions-tails.md), [5.2 — Correlation, OLS & Cointegration](02-correlation-regression-timeseries.md).

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Define a **factor** and trace asset-pricing evolution from **CAPM** through **Fama-French 3-Factor**, **Carhart 4-Factor**, and **Fama-French 5-Factor** models.
2. Construct clean cross-sectional alpha signals using **winsorization**, **ranking**, **z-scoring**, and **sector neutralization**.
3. Execute the **Fama-MacBeth two-pass regression** to test whether a factor earns a statistically significant risk premium over time.
4. Evaluate signal quality using **Information Coefficient (IC)**, **Rank IC**, **ICIR**, hit rate, turnover, and alpha decay.
5. Apply **Grinold & Kahn's Fundamental Law of Active Management** (`IR ≈ TC × IC × √BR`) to explain why modest skill across hundreds of independent bets beats a single concentrated guess.

---

## Concept 1: What Is a Factor? & Multi-Factor Asset Pricing

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Think of a restaurant dish like a stock's return. You might think the chef invented a brand-new flavor ("alpha"), until a food scientist breaks it down into basic nutrients: salt, fat, sugar, and spice. In equities, **factors** are those basic return nutrients!

Decades of global market research discovered five durable return drivers beyond simply owning the market (**Beta**):
1. **Value:** Cheap businesses (low P/B, P/E, EV/EBITDA) beating expensive glamour stocks.
2. **Momentum:** Recent 6–12 month winners continuing to outperform recent losers.
3. **Quality:** Profitable, low-leverage, stable-earnings firms outperforming junk.
4. **Low-Volatility:** Boring, steady stocks earning far better risk-adjusted returns than lottery-ticket high-beta stocks.
5. **Size:** Smaller-cap firms compensating investors for illiquidity and distress risk.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
CAPM (1-Factor):
  E[R_i] - R_f = β_MKT · (E[R_M] - R_f)

Fama-French 3-Factor + Carhart Momentum (4-Factor):
  E[R_i] - R_f = β_MKT·ERP + β_SMB·SMB + β_HML·HML + β_UMD·UMD

Fama-French 5-Factor (adds Profitability RMW & Investment CMA):
  E[R_i] - R_f = β_MKT·ERP + β_SMB·SMB + β_HML·HML + β_RMW·RMW + β_CMA·CMA

True Alpha = Realized Return - Factor-Explained Return
```

Worked attribution example: Suppose `R_f = 6.0%`, `ERP = 7.0%`, `SMB = 2.0%`, `HML = 3.0%`, `UMD = 4.0%`. A fund delivers `18.0%` with exposures `β_MKT = 1.1`, `β_SMB = 0.2`, `β_HML = 0.5`, `β_UMD = -0.3`:
- Factor-explained return = `6.0% + 1.1(7.0%) + 0.2(2.0%) + 0.5(3.0%) - 0.3(4.0%) = 14.4%`.
- True unexplained **alpha** = `18.0% - 14.4% = +3.6%` (NOT `+5.0%` over the `13.0%` market!).

```python
from decimal import Decimal

rf = Decimal("0.060")
premia = {
    "MKT": Decimal("0.070"),
    "SMB": Decimal("0.020"),
    "HML": Decimal("0.030"),
    "UMD": Decimal("0.040"),
}
betas = {
    "MKT": Decimal("1.1"),
    "SMB": Decimal("0.2"),
    "HML": Decimal("0.5"),
    "UMD": Decimal("-0.3"),
}
realized = Decimal("0.180")
factor_expected = rf + sum(betas[k] * premia[k] for k in premia)
true_alpha = realized - factor_expected

print(f"FactorExpected={factor_expected:.2%}, TrueAlpha={true_alpha:.2%}")
# FactorExpected=14.40%, TrueAlpha=3.60%
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **The "Factor Zoo" trap:** Over 400 published "factors" exist in academic journals; most vanish out-of-sample because they were mined by luck rather than anchored in risk compensation or behavioral bias.
- **Factor crowding & crashes:** Momentum suffers sudden violent reversals ("momentum crashes") right after bear-market bottoms when beaten-down junk stocks skyrocket 100% in weeks while safe winners lag.

---

## Concept 2: Cross-Sectional Signal Construction (Winsorize -> Z-Score -> Neutralize)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine judging athletes across two totally different sports—swimming and sprinting—by raw finish times in seconds. If you pick the fastest raw times, you pick 100% sprinters and 0% swimmers! You did not select the best athletes; you just made a giant bet on track vs. pool.

Raw stock signals have the exact same trap. During an IT boom, raw 6-month momentum will rank every IT stock at the top and every Bank at the bottom. To bet on **stock-picking skill** instead of accidental sector bets, institutional quants run a strict 3-step hygiene pipeline:
1. **Winsorize:** Cap crazy outliers (e.g., at `±3σ` or 1st/99th percentiles) so one penny-stock data glitch does not hijack the whole portfolio.
2. **Sector Neutralize:** Subtract each stock's *own sector mean* (compare IT against IT, Banks against Banks).
3. **Z-Score:** Divide by the cross-sectional standard deviation so every signal lives on a clean unitless scale (`mean = 0, std = 1`).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
For stock i in sector g at date t:
  1. Winsorize:  x_i^w = clamp(x_i, lower_cap, upper_cap)
  2. Neutralize: z_{i,g} = (x_i^w - μ_g) / σ_g
     ==> Inside every sector g: mean(z) = 0, std(z) = 1
     ==> Zero net capital tilt toward any sector!
```

Worked example: Tech had a booming quarter (`[+17%, +11%, +9%, +3%]`, sector mean `+10%`, `σ = 5%`), while Banks struggled (`[-3%, -9%, -11%, -17%]`, sector mean `-10%`, `σ = 5%`).
- Raw momentum goes 100% long Tech and 100% short Banks (pure sector bet!).
- Sector-neutral z-scores for Tech: `[+1.40, +0.20, -0.20, -1.40]`.
- Sector-neutral z-scores for Banks: `[+1.40, +0.20, -0.20, -1.40]`.
- Now your portfolio buys the best Tech AND best Bank, and shorts the worst Tech AND worst Bank!

```python
from decimal import Decimal


def winsorize_and_zscore(
    raw: list[Decimal],
    lo: Decimal,
    hi: Decimal,
) -> list[Decimal]:
    clipped = [max(lo, min(hi, v)) for v in raw]
    n = Decimal(len(clipped))
    mu = sum(clipped) / n
    var = sum((v - mu) ** 2 for v in clipped) / n
    sigma = var.sqrt()
    return [(v - mu) / sigma for v in clipped]


tech = [Decimal("0.17"), Decimal("0.11"), Decimal("0.09"), Decimal("0.03")]
banks = [Decimal("-0.03"), Decimal("-0.09"), Decimal("-0.11"), Decimal("-0.17")]

z_tech = winsorize_and_zscore(tech, Decimal("-0.25"), Decimal("0.25"))
z_banks = winsorize_and_zscore(banks, Decimal("-0.25"), Decimal("0.25"))

print("Tech Z :", [round(z, 2) for z in z_tech])
print("Banks Z:", [round(z, 2) for z in z_banks])
# Tech Z : [Decimal('1.40'), Decimal('0.20'), Decimal('-0.20'), Decimal('-1.40')]
# Banks Z: [Decimal('1.40'), Decimal('0.20'), Decimal('-0.20'), Decimal('-1.40')]
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Tiny-sector distortion:** If a sector only contains 2 listed stocks (e.g., Telecom), sector z-scoring forces one stock to `+1.0` and the other to `-1.0` even if both are mediocre. Merge thin sectors into broader super-sectors before neutralizing.
- **Over-neutralization:** Neutralizing against 50 tiny micro-industries plus market-cap plus beta plus volatility can scrub away the very economic signal you wanted to harvest. Always measure post-neutralization IC!

---

## Concept 3: Fama-MacBeth Two-Pass Regression

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you want to know if tall basketball players really earn higher salaries—not just in one lucky season, but consistently over 20 seasons. You could pool all 20 years into one giant spreadsheet, but a single league-wide TV deal boom in Year 12 would distort every player simultaneously (cross-sectional correlation!).

Eugene Fama and James MacBeth (1973) invented a brilliantly clean two-step workaround:
- **Pass 1 (Measure Traits):** Measure each stock's sensitivity (`β`) to a factor over time.
- **Pass 2 (Grade Every Month Separately):** In January, regress stock returns against `β` to measure January's payoff (`λ_Jan`). Repeat in February (`λ_Feb`), March (`λ_Mar`), ..., up to month `T`.
- Finally, average the `T` monthly payoffs (`λ_1 ... λ_T`) and run a simple `t`-test on that time series! Because every cross-section is collapsed into one monthly number, cross-sectional correlation across stocks disappears automatically.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Pass 1 (Time-Series OLS for each stock i = 1..N):
  R_{i,t} - R_{f,t} = α_i + β_i · F_t + ε_{i,t}    ==> estimates β_i

Pass 2 (Cross-Sectional OLS at each date t = 1..T):
  R_{i,t} = γ_{0,t} + λ_t · β_i + η_{i,t}          ==> estimates monthly premium λ_t

Fama-MacBeth Test Statistic:
  λ_bar   = (1 / T) × Σ λ_t
  s_λ     = √[ (1 / (T - 1)) × Σ (λ_t - λ_bar)² ]
  SE(λ)   = s_λ / √T
  t_FM    = λ_bar / SE(λ)
```

Worked example over `T = 4` months with estimated monthly factor premia `λ = [+1.2%, +0.8%, +1.4%, +0.6%]`:
- Mean premium `λ_bar = +1.00%` per month.
- Sample std `s_λ = 0.3651%`.
- Standard error `SE(λ) = 0.3651% / √4 = 0.1826%`.
- `t_FM = 1.00% / 0.1826% = 5.48` (strong evidence of a positive risk premium!).

```python
from decimal import Decimal

lambdas = [Decimal("0.012"), Decimal("0.008"), Decimal("0.014"), Decimal("0.006")]
t_count = Decimal(len(lambdas))
mean_lam = sum(lambdas) / t_count
var_lam = sum((x - mean_lam) ** 2 for x in lambdas) / (t_count - Decimal("1"))
se_lam = var_lam.sqrt() / t_count.sqrt()
t_fm = mean_lam / se_lam

print(f"MeanPremium={mean_lam:.4%}, SE={se_lam:.4%}, Fama-MacBeth t={t_fm:.2f}")
# MeanPremium=1.0000%, SE=0.1826%, Fama-MacBeth t=5.48
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Errors-in-Variables (Shanken bias):** Because `β_i` in Pass 2 is an *estimated* number (not truth), measurement noise attenuates `λ_t` toward zero. Grouping stocks into portfolios or applying the **Shanken correction** mitigates this.
- **Autocorrelated `λ_t`:** Fama-MacBeth fixes cross-sectional correlation across stocks, NOT serial correlation across months. If `λ_t` persists across consecutive months, apply Newey-West adjustment to `SE(λ)`.

---

## Concept 4: Measuring Signal Skill (IC, ICIR, Decay) & The Fundamental Law

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

How does a Las Vegas casino beat the smartest high-rollers on Earth with a tiny 2% edge on roulette? **Volume of independent spins!** One spin is a coin flip; 100,000 independent spins turn a tiny 2% edge into mathematical certainty.

Quantitative alpha works identically. **Information Coefficient (IC)** is your per-bet forecasting skill—specifically the rank correlation between today's signal scores and next period's realized stock returns. A great daily equity IC is just `0.03` to `0.06`! **Grinold & Kahn's Fundamental Law of Active Management** reveals the punchline: your risk-adjusted excess return (**Information Ratio, IR**) equals your skill (**IC**) multiplied by the **square root of Breadth (`√BR`)**—the number of independent bets you make per year—scaled by how cleanly constraints let you trade them (**Transfer Coefficient, TC**).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Rank Information Coefficient (Spearman Rank Correlation):
  IC_t   = 1 - [ 6 × Σ d_i² ] / [ N × (N² - 1) ]
           where d_i = rank(signal_i) - rank(forward_return_i)

IC Information Ratio (Consistency of Skill):
  ICIR   = Mean(IC_t) / StdDev(IC_t)

Fundamental Law of Active Management (Grinold & Kahn / Clarke et al.):
  IR     ≈ TC × IC × √BR
  where:
    IR = Annualized Excess Return / Tracking Error
    IC = Expected cross-sectional skill per bet
    BR = Number of independent active bets per year
    TC = Transfer Coefficient in [0, 1] (1.0 = unconstrained, <1 = long-only/turnover caps)
```

Worked comparison:
- **Concentrated Stock-Picker:** Incredible skill `IC = 0.15`, `BR = 4` independent bets/year, `TC = 0.80` -> `IR = 0.80 × 0.15 × √4 = 0.24`.
- **Systematic Quant:** Modest skill `IC = 0.04`, `BR = 400` independent bets/year, `TC = 0.75` -> `IR = 0.75 × 0.04 × √400 = 0.60` (2.5x higher Information Ratio despite nearly 4x lower per-bet skill!).

```python
from decimal import Decimal


def spearman_rank_ic(sig_ranks: list[int], ret_ranks: list[int]) -> Decimal:
    n = Decimal(len(sig_ranks))
    sum_d2 = sum(Decimal((a - b) ** 2) for a, b in zip(sig_ranks, ret_ranks))
    return Decimal("1") - (Decimal("6") * sum_d2) / (n * (n ** 2 - Decimal("1")))


ic_sample = spearman_rank_ic([1, 2, 3, 4, 5], [1, 3, 2, 4, 5])
ir_concentrated = Decimal("0.80") * Decimal("0.15") * Decimal("4").sqrt()
ir_quant = Decimal("0.75") * Decimal("0.04") * Decimal("400").sqrt()

print(f"Sample Rank IC={ic_sample:.4f}")
print(f"IR Concentrated={ir_concentrated:.2f} vs IR Quant={ir_quant:.2f}")
# Sample Rank IC=0.9000
# IR Concentrated=0.24 vs IR Quant=0.60
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Fake Breadth:** Buying 200 stocks that all move together with one macro factor (e.g., 200 rate-sensitive banks) is NOT `BR = 200`—your *effective* independent breadth might only be `BR = 3`! Similarly, rebalancing a slow 12-month momentum signal every single day does not multiply `BR` by 252; overlapping bets are correlated.
- **Turnover & Decay:** An alpha with `IC = 0.08` at 1-day horizon that decays to `0.00` by Day 2 requires massive turnover that often costs more in brokerage, STT, and market impact than the signal earns! Always plot the **IC decay curve** (1d, 5d, 20d, 60d forward returns).

---

## Step 4: The Feynman Blank-Page Checkpoint

Close the book and explain these four ideas in plain English:

1. Why can a mutual fund beat the NIFTY 50 by `+5%` and still have near-zero true alpha?
2. Trace the exact 3 steps to convert raw P/E ratios across 500 NSE stocks into a clean, sector-neutral cross-sectional signal.
3. Why did Fama and MacBeth run `T` separate cross-sectional regressions instead of one giant pooled OLS regression?
4. How can a quant fund with `IC = 0.04` crush a brilliant discretionary stock-picker with `IC = 0.15` on risk-adjusted returns?

```text
RAW CROSS-SECTIONAL FEATURE (Momentum, Value, Quality)
       │
       ├──► Step 1: Winsorize Outliers (±3σ)
       ├──► Step 2: Sector-Neutral Z-Score (μ_g = 0, σ_g = 1)
       │
       ├──► RESEARCH GATE 1: Rank IC, ICIR, & IC Decay (1d / 5d / 20d)
       ├──► RESEARCH GATE 2: Fama-MacBeth Two-Pass t-stat (|t_FM| > 2.0)
       │
       └──► PORTFOLIO CONSTRUCTION (TC × IC × √BR)
              └── Check Turnover, Effective Breadth, and Cost-Adjusted IR
```

---

## Tantra Verification Lab

### Lab Goal

Build and inspect a systematic cross-sectional factor strategy using Tantra's verified `tantra.portfolio_strategy` builder (`momentum`, `low_volatility`, `TopN`, `EqualWeight`, `MonthlyFirstSession`, `NamedUniverse`) and verify Rank IC / sector-neutral z-scoring in pure `Decimal`.

### Code

```python
from decimal import Decimal
from tantra.portfolio_strategy import (
    EqualWeight,
    MonthlyFirstSession,
    NamedUniverse,
    TopN,
    build_portfolio_strategy,
    low_volatility,
    momentum,
)

# 1. Compose a declarative multi-factor strategy (Momentum + Low-Volatility)
factor_strategy = build_portfolio_strategy(
    name="tantra_mom_lowvol_top10",
    universe=NamedUniverse("NIFTY50"),
    rebalance=MonthlyFirstSession(),
    signals=[momentum(lookback=126), low_volatility(lookback=63)],
    selection=TopN(10),
    weighting=EqualWeight(),
)
print(f"Built strategy: {factor_strategy}")

# 2. Verify cross-sectional Rank IC and Fundamental Law IR (Decimal only)
def rank_ic(signal_ranks: list[int], fwd_ret_ranks: list[int]) -> Decimal:
    n = Decimal(len(signal_ranks))
    d2 = sum(Decimal((a - b) ** 2) for a, b in zip(signal_ranks, fwd_ret_ranks))
    return Decimal("1") - (Decimal("6") * d2) / (n * (n ** 2 - Decimal("1")))

monthly_ics = [
    rank_ic([1, 2, 3, 4, 5, 6], [1, 2, 4, 3, 5, 6]),
    rank_ic([1, 2, 3, 4, 5, 6], [2, 1, 3, 4, 6, 5]),
    rank_ic([1, 2, 3, 4, 5, 6], [1, 3, 2, 5, 4, 6]),
]
n_m = Decimal(len(monthly_ics))
mean_ic = sum(monthly_ics) / n_m
std_ic = (sum((x - mean_ic) ** 2 for x in monthly_ics) / (n_m - Decimal("1"))).sqrt()
icir = mean_ic / std_ic
print(f"MeanIC={mean_ic:.4f}, StdIC={std_ic:.4f}, ICIR={icir:.2f}")
```

Run the full Tantra factor research scripts to see cross-sectional factor models and Fama-MacBeth regressions in action:
- `python tantra-examples/examples/09_alpha30_factor_model.py`
- `python tantra-examples/examples/15_fama_macbeth_factor_regression.py`

### Expected Output

- Declarative `factor_strategy` constructed cleanly with monthly rebalancing and Top-10 selection.
- Exact `Decimal` `MeanIC = 0.8667` (`[0.9429, 0.8857, 0.7714]`), `StdIC = 0.0874`, `ICIR = 9.92` on the toy 6-stock rank series.

### Perturbation Challenge

Swap `TopN(10)` with `TopN(5)` and analyze what happens to effective breadth (`BR`) and Transfer Coefficient (`TC`) under the Fundamental Law. Also inject one extreme `+500%` outlier into a raw sector score list and compare z-scores *before* vs. *after* winsorization.

### Hand-in Checklist

- [ ] Executed `09_alpha30_factor_model.py` and `15_fama_macbeth_factor_regression.py`.
- [ ] Verified zero `float` values in custom signal-processing code.
- [ ] Measured how winsorization preserves cross-sectional discrimination when one ticker has a corrupt print.

---

## Practice Problems

1. **Multi-Factor Alpha:** Risk-free rate is `6%`, `ERP = 8%`, `HML = 4%`. A stock with `β_MKT = 0.9` and `β_HML = 0.5` returns `17.2%`. What is its factor-adjusted alpha?
2. **Sector Neutralization:** Four Pharma stocks have raw quality scores `[80, 60, 40, 20]`. Compute their exact sector-neutral z-scores (using population std dev).
3. **Spearman Rank IC:** Across 4 stocks, your signal ranks are `[1, 2, 3, 4]` and realized next-month return ranks are `[2, 1, 4, 3]`. Compute exact Rank IC.
4. **Fundamental Law:** A long-only quant fund has `IC = 0.05`, `BR = 100`, and `TC = 0.60` (long-only constraint). What is its expected Information Ratio? If lifting the shorting constraint raises `TC` to `0.90`, how much does `IR` improve?
5. **Fama-MacBeth Precision:** A factor earns an average monthly premium `λ_bar = +0.40%` with monthly std dev `s_λ = 1.60%` over `T = 64` months. Compute `t_FM`. Is the factor statistically significant at the 5% level (`|t| >= 1.96`)?

### Solutions

1. Factor expected return `= 6% + 0.9(8%) + 0.5(4%) = 6% + 7.2% + 2.0% = 15.2%`. Alpha `= 17.2% - 15.2% = +2.0%`.
2. Mean `= 50`. Deviations `= [+30, +10, -10, -30]`. Pop variance `= (900 + 100 + 100 + 900) / 4 = 500`, `σ = √500 = 22.3607`. Z-scores `= [+1.3416, +0.4472, -0.4472, -1.3416]`.
3. `d = [-1, +1, -1, +1]`, `Σ d² = 4`. `IC = 1 - (6 × 4) / (4 × 15) = 1 - 24/60 = +0.60`.
4. Long-only `IR = 0.60 × 0.05 × √100 = 0.30`. Long-short `IR = 0.90 × 0.05 × 10 = 0.45` (a **+50%** jump in risk-adjusted alpha without improving forecasting skill!).
5. `SE(λ) = 1.60% / √64 = 1.60% / 8 = 0.20%`. `t_FM = 0.40% / 0.20% = 2.00 >= 1.96` -> statistically significant at 5%!

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| --- | --- | --- | --- | --- | --- |
| 1. Which factor does the Carhart 4-factor model add to Fama-French 3-factor? | Low-Volatility | Quality | Momentum (UMD) | Liquidity | C |
| 2. Why do quants winsorize raw factor scores before z-scoring? | To increase leverage | To prevent extreme outliers from distorting mean and std dev | To eliminate transaction costs | To maximize beta | B |
| 3. What is the main purpose of sector neutralization? | To bet on the hottest sector | To ensure signal scores pick winners within sectors without accidental sector tilts | To double portfolio volatility | To eliminate all stock-specific risk | B |
| 4. What does Pass 2 of Fama-MacBeth estimate at each period `t`? | Individual stock beta `β_i` | The cross-sectional factor risk premium `λ_t` | Annualized volatility | Portfolio turnover | B |
| 5. In institutional daily equity research, a consistent Rank IC of `+0.05` across 500 stocks is considered: | Terrible (random noise) | Strong, highly valuable alpha | Impossible mathematically | Equal to 5% annual return | B |
| 6. According to the Fundamental Law (`IR ≈ TC × IC × √BR`), quadrupling independent breadth `BR` multiplies `IR` by: | `4×` | `2×` | `16×` | `1×` | B |
| 7. Which parameter in the Fundamental Law captures drag from long-only, position-limit, or turnover constraints? | `IC` | `BR` | `TC` (Transfer Coefficient) | `R²` | C |

---

## Glossary

- **Breadth (`BR`)**: Number of statistically independent active investment decisions made per year.
- **Carhart 4-Factor Model**: Fama-French 3-factor model (Market, Size, Value) plus Momentum (`UMD`).
- **Factor**: A systematic, economically grounded characteristic explaining cross-sectional differences in asset returns.
- **Fama-MacBeth Regression**: Two-pass estimation procedure computing period-by-period cross-sectional factor premia `λ_t` and testing their time-series mean against zero.
- **Fundamental Law of Active Management**: Grinold & Kahn relation `IR ≈ TC × IC × √BR` linking skill, breadth, and implementation efficiency to Information Ratio.
- **IC Decay**: Profile of Information Coefficient across increasing forward return horizons (e.g., 1d, 5d, 20d, 60d).
- **ICIR**: Mean Information Coefficient divided by the standard deviation of IC across periods, measuring skill consistency.
- **Information Coefficient (IC)**: Cross-sectional (usually Spearman rank) correlation between predicted signal scores and realized forward returns.
- **Sector Neutralization**: Centering and scaling factor scores within each industry group so net sector exposure equals zero.
- **Transfer Coefficient (`TC`)**: Correlation between unconstrained optimal alpha weights and constrained live portfolio weights (`0` to `1`).
- **Winsorization**: Clipping extreme feature values to specified percentile or z-score caps rather than deleting the observations.

---

**Next:** [5.4 — Backtesting Science, Biases, Walk-Forward, Monte Carlo & Deflated Sharpe](04-backtesting-overfitting-dsr.md)
