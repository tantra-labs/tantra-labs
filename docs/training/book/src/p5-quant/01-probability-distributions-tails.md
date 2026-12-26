# 5.1 — Probability, Return Distributions, Skewness, Kurtosis & Fat Tails

> **Part V:** Quantitative Analysis & Systematic Research  
> **Focus:** Probability Intuition, Higher Moments, Fat Tails, Drawdown Geometry & Estimation Error  
> **PLO:** Model asset returns with exact `Decimal` statistics, diagnose non-normal tail risk, and quantify why estimating mean return is far harder than estimating volatility.  
> **Prerequisites:** Part I–IV foundations (capital markets mechanics, instruments, and price action).

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Apply conditional probability and Bayes' theorem to update confidence in a trading thesis as new evidence arrives.
2. Compute mean, median, mode, range, sample vs. population variance, and annualized volatility (`σ_ann = σ_daily × √252`) using exact `Decimal` arithmetic.
3. Interpret **skewness** (short-volatility crash asymmetry vs. trend-following convexity) and **excess kurtosis** (leptokurtic fat tails).
4. Contrast Normal and Log-Normal return models against empirical equity returns and explain why "5-sigma" market shocks happen every few years.
5. Map **drawdown geometry** and underwater curves, computing Max Drawdown, Recovery Factor, and Calmar intuition.
6. Prove via the **Standard Error of the Mean** why estimating expected return (`μ`) requires decades of data while volatility (`σ`) can be estimated in months.

---

## Concept 1: First-Principles Probability & Bayesian Thesis Updating

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine you are fishing in a lake where only 1 out of every 5 fish is a rare golden trout (your **prior** belief: 20%). You buy a fish-finder sonar that beeps 80% of the time when a golden trout swims underneath, and falsely beeps 10% of the time for ordinary carp. Suddenly, the sonar beeps! Should you be 80% sure there is a golden trout below?

No! Because ordinary carp outnumber golden trout 4 to 1, a 10% false alarm rate across a huge crowd of carp still produces plenty of false beeps. **Bayes' theorem** is simply disciplined bookkeeping: you start with how rare genuine edge is (the base rate), multiply by how sharp your test is, and avoid fooling yourself into thinking one good backtest proves you found gold.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For a trade hypothesis `E` ("strategy has true positive edge") and observed evidence `B` ("strategy passed our backtest"):

```text
Conditional probability:
  P(E | B) = P(E and B) / P(B)

Bayes' Theorem:
  P(E | B) = [ P(B | E) × P(E) ] / P(B)

Law of Total Probability for the denominator:
  P(B) = P(B | E) × P(E) + P(B | not E) × P(not E)
```

Plug in realistic research numbers:
- Prior `P(E) = 0.20` (only 20% of raw hypotheses have real economic edge).
- True positive rate `P(B | E) = 0.80`.
- False positive rate `P(B | not E) = 0.10`.

```text
P(B)     = (0.80 × 0.20) + (0.10 × 0.80) = 0.16 + 0.08 = 0.24
P(E | B) = 0.16 / 0.24 = 0.6667 (66.67%)
```

```python
from decimal import Decimal


def bayes_posterior(
    prior: Decimal,
    true_positive: Decimal,
    false_positive: Decimal,
) -> Decimal:
    p_not_edge = Decimal("1") - prior
    p_pass = (true_positive * prior) + (false_positive * p_not_edge)
    return (true_positive * prior) / p_pass


posterior = bayes_posterior(
    prior=Decimal("0.20"),
    true_positive=Decimal("0.80"),
    false_positive=Decimal("0.10"),
)
print(f"Posterior P(Edge | Pass) = {posterior:.4f}")  # 0.6667
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Base-rate neglect:** Retail traders ignore `P(E)` and act as if a passing backtest means 95% certainty. If you randomly mine 1,000 indicator combinations where `P(E) = 0.01` and `P(B | not E) = 0.05`, a passing test gives `P(E | B) = 0.008 / (0.008 + 0.0495) = 13.9%` — still overwhelmingly likely to be noise!
- **Correlated evidence illusion:** Running the same idea on NIFTY 50 and Bank Nifty and calling it "two independent confirmations" double-counts correlated evidence, inflating your posterior artificially.

---

## Concept 2: Descriptive Statistics, Sample Variance & Volatility Annualization

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose two cricket batters both average 40 runs per match (the **mean**). Batter A scores 38, 40, 41, 39, 42. Batter B scores 0, 120, 0, 80, 0. The average alone hides everything about survival! **Variance** and **standard deviation** measure how wildly scores swing around the average.

Why do we scale daily volatility by `√252` instead of `252` to get annual volatility? Picture a drunk person taking one random step left or right each day. After 252 days, they do not walk 252 steps in one straight line—many left and right steps cancel out. In a random walk, *variance* grows linearly with time (`T`), so *standard deviation* (the square root of variance) grows with `√T`.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For a return series `r_1, r_2, ..., r_N`:

```text
Sample Mean:          μ = (1 / N) × Σ r_i
Population Variance:  σ²_pop = (1 / N) × Σ (r_i - μ)²
Sample Variance:      s²     = (1 / (N - 1)) × Σ (r_i - μ)²   [Bessel's correction]
Sample Std Dev:       s      = √(s²)
Annualized Vol:       σ_ann  = s_daily × √252
```

Why divide by `N - 1` for a sample? Because `μ` is estimated from the same `N` points, the data are always slightly closer to their own sample mean than to the true unknown population mean. Dividing by `N - 1` corrects that downward bias.

Worked example with 5 daily returns `[+1%, -2%, +3%, -1%, +4%]`:
- Sum = `+5%` -> Mean `μ = +1.00%`, Median = `+1.00%`, Range = `4% - (-2%) = 6.00%`.
- Deviations `(r_i - μ)` = `[0.00, -0.03, +0.02, -0.02, +0.03]`.
- Sum of squared deviations = `0 + 0.0009 + 0.0004 + 0.0004 + 0.0009 = 0.0026`.
- Population variance = `0.0026 / 5 = 0.00052` (`σ_pop = 2.2804%`).
- Sample variance = `0.0026 / 4 = 0.00065` (`s = 2.5495%`).
- Annualized volatility = `0.0254951 × √252 = 40.4722%`.

```python
from decimal import Decimal

daily_returns = [
    Decimal("0.01"),
    Decimal("-0.02"),
    Decimal("0.03"),
    Decimal("-0.01"),
    Decimal("0.04"),
]
n = Decimal(len(daily_returns))
mu = sum(daily_returns) / n
sq_devs = [(r - mu) ** 2 for r in daily_returns]
sample_var = sum(sq_devs) / (n - Decimal("1"))
sample_std = sample_var.sqrt()
ann_vol = sample_std * Decimal("252").sqrt()

print(f"Mean={mu:.4%}, SampleStd={sample_std:.4%}, AnnVol={ann_vol:.4%}")
# Mean=1.0000%, SampleStd=2.5495%, AnnVol=40.4722%
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **The `√252` trap:** Scaling by `√252` strictly requires **independent and identically distributed (i.i.d.)** returns. If returns are positively autocorrelated (trending or illiquid funds with stale NAVs), true annual volatility is *higher* than `s_daily × √252`. If returns mean-revert, true annual volatility is *lower*.
- **Volatility clustering:** Real markets alternate between quiet 10% vol regimes and panic 45% vol regimes (GARCH behavior). A single unconditional `σ` blinds you to regime shifts.

---

## Concept 3: Higher Moments — Skewness, Kurtosis & Fat Tails

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine two arcade games with the exact same average payout and standard deviation:
- **Game A (Negative Skew — Short Volatility):** You win ₹100 nine days in a row, and on day ten a trapdoor opens and swallows ₹900. It feels like "steady passive income" until the trapdoor wipes out months of gains in one afternoon.
- **Game B (Positive Skew — Trend Following):** You lose ₹100 nine days in a row testing small breakouts, and on day ten you catch a ₹900 runaway trend. It feels frustrating day-to-day, yet you can never blow up in a single bar.

**Skewness** measures which side has the longer tail. **Kurtosis** measures how *heavy* the extreme tails are compared to a polite bell curve. A bell curve thinks a 5-standard-deviation day happens once every ~14,000 years; real markets deliver them every few years because liquidity evaporates during panics.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Let `z_i = (r_i - μ) / σ` be the standardized return:

```text
Skewness (3rd standardized moment):
  γ_3 = (1 / N) × Σ z_i³
  γ_3 < 0 : Left-skewed (crash risk; short puts, carry trades, equity indices)
  γ_3 > 0 : Right-skewed (lottery / convex payoff; trend following, long options)

Kurtosis (4th standardized moment):
  γ_4 = (1 / N) × Σ z_i⁴
  Excess Kurtosis = γ_4 - 3
  Excess > 0 : Leptokurtic (fat tails & sharp peak — real financial markets)
  Excess = 0 : Mesokurtic (Gaussian bell curve)
  Excess < 0 : Platykurtic (thin tails)
```

Worked example comparing Short-Vol (`[+1% × 9, -9%]`) vs. Trend-Following (`[-1% × 9, +9%]`):
- Both have exact mean `μ = 0.00%` and population standard deviation `σ = 3.00%`!
- Short-Vol standardized scores: nine `+1/3` and one `-3`.
  - Skewness `γ_3 = [9 × (1/27) + (-27)] / 10 = -2.6667`.
  - Kurtosis `γ_4 = [9 × (1/81) + 81] / 10 = 8.1111` -> Excess Kurtosis = `+5.1111`.
- Trend-Following has the exact opposite skewness `+2.6667` and identical Excess Kurtosis `+5.1111`.

```python
from decimal import Decimal


def higher_moments(series: list[Decimal]) -> tuple[Decimal, Decimal, Decimal]:
    n = Decimal(len(series))
    mu = sum(series) / n
    var_pop = sum((r - mu) ** 2 for r in series) / n
    sigma = var_pop.sqrt()
    z_scores = [(r - mu) / sigma for r in series]
    skew = sum(z ** 3 for z in z_scores) / n
    kurt = sum(z ** 4 for z in z_scores) / n
    return sigma, skew, kurt - Decimal("3")


short_vol = [Decimal("0.01")] * 9 + [Decimal("-0.09")]
trend = [Decimal("-0.01")] * 9 + [Decimal("0.09")]

print("Short-Vol (σ, skew, ex_kurt):", [round(x, 4) for x in higher_moments(short_vol)])
print("Trend     (σ, skew, ex_kurt):", [round(x, 4) for x in higher_moments(trend)])
# Short-Vol: [Decimal('0.0300'), Decimal('-2.6667'), Decimal('5.1111')]
# Trend    : [Decimal('0.0300'), Decimal('2.6667'), Decimal('5.1111')]
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **The Gaussian 5-sigma lie:** Under a Normal bell curve, a `5σ` daily loss has probability `0.000000287` (roughly once in 13,800 trading years). Yet the 1987 crash (`~20σ`), 2008 GFC, March 2020 COVID circuit breakers, and June 4, 2024 Indian election-day shock happened within one human lifetime! Never size leverage using Gaussian tail probabilities.
- **Unstable sample kurtosis:** Because kurtosis raises outliers to the 4th power (`z⁴`), one single black-swan day can double or triple sample kurtosis overnight. Always pair moment checks with tail percentiles and stress scenarios.

---

## Concept 4: Normal vs. Log-Normal Models & Drawdown Geometry

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

If you own a ₹100 stock and it falls 50% to ₹50, you do not need a 50% bounce to get back to even—you need a **100% rally**! Losses hurt nonlinearly because every percentage drop shrinks the capital base that must do the climbing back.

A Normal distribution on *prices* would allow a stock price to drop below ₹0 (impossible for limited-liability shares). That is why quants model **log returns** (`ln(P_t / P_{t-1})`), which makes future *prices* **Log-Normal** (always strictly positive, naturally right-skewed over long horizons). Meanwhile, an **underwater curve** tracks how far below its all-time high your portfolio currently sits—your real-world emotional pain gauge.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Simple Return:     R_t = (P_t / P_{t-1}) - 1
Log Return:        r_t = ln(P_t / P_{t-1}) = ln(1 + R_t)
Time-Additivity:   ln(P_T / P_0) = r_1 + r_2 + ... + r_T

Drawdown at time t:
  Peak_t      = max(Equity_0, ..., Equity_t)
  DD_t        = (Equity_t - Peak_t) / Peak_t       (<= 0)
  MaxDD       = max_t |DD_t|
  Recovery %  = MaxDD / (1 - MaxDD)
  Recovery Factor = Total_Return / MaxDD
  Calmar Ratio    = CAGR / MaxDD
```

Worked equity curve `[100, 120, 108, 90, 99, 126]`:
- Running peaks: `[100, 120, 120, 120, 120, 126]`.
- Drawdowns: `[0.0%, 0.0%, -10.0%, -25.0%, -17.5%, 0.0%]`.
- Max Drawdown = `25.0%` (from ₹120 down to ₹90); gain needed to recover = `0.25 / 0.75 = 33.33%`.
- Total Return = `26.0%`; Recovery Factor = `0.26 / 0.25 = 1.04`.

```python
from decimal import Decimal

equity = [
    Decimal("100"),
    Decimal("120"),
    Decimal("108"),
    Decimal("90"),
    Decimal("99"),
    Decimal("126"),
]
peak = equity[0]
drawdowns: list[Decimal] = []
for val in equity:
    if val > peak:
        peak = val
    drawdowns.append((val - peak) / peak)

max_dd = abs(min(drawdowns))
total_ret = (equity[-1] / equity[0]) - Decimal("1")
recovery_needed = max_dd / (Decimal("1") - max_dd)
recovery_factor = total_ret / max_dd

print(f"MaxDD={max_dd:.2%}, RecoveryNeeded={recovery_needed:.2%}, RF={recovery_factor:.2f}")
# MaxDD=25.00%, RecoveryNeeded=33.33%, RF=1.04
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Simple vs. log return aggregation bug:** Log returns add cleanly across **time** (`r_1 + r_2`), while simple returns add cleanly across **assets in a portfolio** (`w_1 R_1 + w_2 R_2`). Never take a weighted average of log returns across stocks—you will understate portfolio return by Jensen's inequality!
- **Drawdown duration blindness:** Two strategies can both have a 15% Max Drawdown, yet Strategy A recovers in 3 weeks while Strategy B stays underwater for 4 years. Always track *time underwater*, not just peak-to-trough depth.

---

## Concept 5: Confidence Intervals & Why Estimating `μ` Is 10x Harder Than `σ`

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine standing on a windy beach trying to tell if a seagull is drifting 1 inch north per minute (`μ`), while gusts blow it 20 inches north and south every second (`σ`). Checking your stopwatch every millisecond tells you *immediately* how violent the wind gusts are (`σ`), because you get thousands of jitter measurements fast.

Does checking every millisecond tell you the seagull's true long-term drift (`μ`) any faster? **No!** Whether you take 1 photo per hour or 1,000 photos per second over a 5-minute span, you only observed 5 minutes of total travel (`P_end - P_start`). Volatility precision scales with the **number of samples** (`N`), whereas mean return precision scales ONLY with the **calendar length in years** (`T`)!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For annualized return `μ_ann`, annualized volatility `σ_ann`, over `T` years (`N = 252 × T` daily observations):

```text
Standard Error of Annualized Mean:
  SE(μ_ann) = σ_ann / √T            (depends ONLY on years T!)

Standard Error of Annualized Volatility (normal approx):
  SE(σ_ann) ≈ σ_ann / √(2 × N)      (shrinks rapidly with high-frequency N!)

95% Confidence Interval for μ_ann:
  CI_95 = μ_ann ± 1.96 × SE(μ_ann)

Years required for statistical significance (t-stat >= 2.0):
  t = (μ_ann / σ_ann) × √T = SR × √T   ==>   T >= (2 / SR)²
```

Worked example: Strategy with `μ_ann = 10%`, `σ_ann = 20%` (`SR = 0.50`) over `T = 4` years (`N = 1,008` daily bars):
- `SE(μ_ann) = 0.20 / √4 = 0.1000` (10.00%). 95% CI = `[-9.60%, +29.60%]` — you cannot even prove `μ > 0`!
- `SE(σ_ann) = 0.20 / √2016 = 0.00445` (0.45%). 95% CI = `[19.13%, 20.87%]` — razor-sharp!
- Years needed to prove a `0.50` Sharpe strategy is statistically non-zero at `t = 2`: `T = (2 / 0.50)² = 16` years!

```python
from decimal import Decimal

mu_ann = Decimal("0.10")
sigma_ann = Decimal("0.20")
years = Decimal("4")
n_obs = Decimal("252") * years

se_mu = sigma_ann / years.sqrt()
se_sigma = sigma_ann / (Decimal("2") * n_obs).sqrt()
z_95 = Decimal("1.96")

ci_mu_lo, ci_mu_hi = mu_ann - z_95 * se_mu, mu_ann + z_95 * se_mu
ci_sig_lo, ci_sig_hi = sigma_ann - z_95 * se_sigma, sigma_ann + z_95 * se_sigma

print(f"SE(mu)={se_mu:.2%}, 95% CI=[{ci_mu_lo:.2%}, {ci_mu_hi:.2%}]")
print(f"SE(sigma)={se_sigma:.2%}, 95% CI=[{ci_sig_lo:.2%}, {ci_sig_hi:.2%}]")
# SE(mu)=10.00%, 95% CI=[-9.60%, 29.60%]
# SE(sigma)=0.45%, 95% CI=[19.13%, 20.87%]
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **The "Merton Paradox" in portfolio design:** Because `SE(μ)` is huge while `SE(σ)` is tiny, portfolios built heavily on forecasted returns (naive Markowitz) blow up out-of-sample, whereas risk-based allocations (minimum variance, inverse volatility) hold up far better.
- **Changing regimes shrink effective `T`:** Waiting 16 years to confirm an edge creates a cruel catch-22—market structure, tick sizes, and competition often kill the alpha long before 16 years pass. That is why quants hunt **cross-sectional breadth** (Chapter 5.3) rather than staring at one single ticker!

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and write out plain-English answers to these four prompts:

1. Why can a trading strategy have an 80% win rate, low daily standard deviation, and still face catastrophic ruin? Sketch the skewness and kurtosis profile.
2. Explain to a non-quant why doubling your sampling rate from daily to hourly sharpens your estimate of volatility (`σ`) but does almost nothing to sharpen your estimate of expected annual return (`μ`).
3. Why is a 50% drawdown *not* symmetric with a 50% rally, and how does this shape position sizing?
4. A quant screens 100 random ideas (`P(Edge) = 0.05`) using a test with 10% false positives. Why is a passing strategy still more likely fake than real?

```text
RAW PRICE SERIES (P_0, P_1, ..., P_T)
       │
       ├──► Simple & Log Returns ──► Mean (μ) [HIGH ESTIMATION ERROR: σ/√T]
       │                         ──► Std Dev (σ) [LOW ERROR: σ/√(2N)] ──► σ_ann = σ × √252
       │
       ├──► Higher Moments ──────► Skewness (γ_3 < 0 crash risk?)
       │                   ──────► Excess Kurtosis (γ_4 - 3 > 0 fat tails?)
       │
       └──► Equity Curve ────────► Underwater Curve ──► MaxDD, Recovery Factor, Calmar
                                        │
                                        ▼
                            BAYESIAN THESIS UPDATE
                     P(Edge | Evidence) -> Trade or Reject?
```

---

## Tantra Verification Lab

### Lab Goal

Use Tantra's exact `Decimal` statistical kernel (`tantra.quant`) and synthetic market bars (`tantra_examples`) to compute returns, mean, sample standard deviation, annualized volatility, skewness, excess kurtosis, and drawdown geometry on a trending series—then compare against a fat-tailed shock.

### Code

```python
from decimal import Decimal
from tantra_examples import SampleInstruments, trending_bars
from tantra.quant import mean, returns, std_dev

# 1. Generate synthetic trending bars for a sample NSE instrument
bars = trending_bars(SampleInstruments.RELIANCE, count=60)
closes = [bar.close for bar in bars]

# 2. Compute simple returns and core stats via tantra.quant (Decimal-native)
rets = returns(closes)
mu_daily = mean(rets)
sigma_daily = std_dev(rets)
ann_vol = sigma_daily * Decimal("252").sqrt()

# 3. Higher moments (exact Decimal)
n = Decimal(len(rets))
z_vals = [(r - mu_daily) / sigma_daily for r in rets]
skew = sum(z ** 3 for z in z_vals) / n
excess_kurt = (sum(z ** 4 for z in z_vals) / n) - Decimal("3")

# 4. Underwater drawdown curve
peak = closes[0]
max_dd = Decimal("0")
for price in closes:
    if price > peak:
        peak = price
    dd = (peak - price) / peak
    if dd > max_dd:
        max_dd = dd

print(f"Obs={len(rets)}, DailyMean={mu_daily:.5f}, DailyStd={sigma_daily:.5f}")
print(f"AnnVol={ann_vol:.2%}, Skew={skew:.3f}, ExcessKurt={excess_kurt:.3f}")
print(f"MaxDrawdown={max_dd:.2%}")
```

Also inspect and run the reference Tantra scripts for statistical forecasting and tail resampling:
- `python tantra-examples/examples/14_timeseries_forecast.py`
- `python tantra-examples/examples/backtesting/05_monte_carlo.py`

### Expected Output

- `Obs=59` daily `Decimal` returns with zero floating-point rounding drift.
- Positive `DailyMean`, moderate `AnnVol` (typically `15%–35%` depending on synthetic trend parameters), near-zero `Skew` and `ExcessKurt` on clean synthetic bars, and bounded `MaxDrawdown`.

### Perturbation Challenge

Inject a single `-12%` crash bar (`Decimal("-0.12")`) into `rets`, recompute `sigma_daily`, `skew`, and `excess_kurt`, and record how much a single 1-day shock shifts `excess_kurt` compared to `mu_daily`.

### Hand-in Checklist

- [ ] Verified every calculation uses `Decimal` (zero `float` values).
- [ ] Computed and compared `SE(μ_ann)` vs. `SE(σ_ann)` for `T = 1, 4, 16` years.
- [ ] Documented how the single `-12%` shock altered skewness and excess kurtosis.

---

## Practice Problems

1. **Bayes' Theorem:** Only 10% of quantitative signals in your pipeline have genuine out-of-sample edge. Your validation gate catches 90% of true edges (`P(Pass|Edge) = 0.90`) and falsely passes 15% of junk signals (`P(Pass|No Edge) = 0.15`). A signal passes. What is the posterior probability it has real edge?
2. **Annualization:** A strategy exhibits a daily sample standard deviation of `1.20%`. Assuming i.i.d. daily returns and 252 trading days, what is its annualized volatility?
3. **Drawdown Recovery:** Your portfolio falls from ₹50,00,000 to ₹35,00,000. What is the percentage drawdown, and what exact percentage gain is required to reach break-even?
4. **Skewness Diagnosis:** Strategy X wins `+0.50%` on 19 days and loses `-9.50%` on day 20. Without running a computer, what is its mean return, and is its skewness positive or negative?
5. **Statistical Significance Horizon:** A fund claims an annualized Sharpe Ratio of `0.80` (`μ_excess = 12%`, `σ = 15%`). How many full years of live track record are needed to reach a `t-stat` of `2.0`?
6. **Log vs. Simple Returns:** A stock rises `+25%` on Day 1 and falls `-20%` on Day 2. Compute the cumulative simple return and the sum of daily log returns. Verify they agree on zero net change.

### Solutions

1. `P(Pass) = (0.90 × 0.10) + (0.15 × 0.90) = 0.09 + 0.135 = 0.225`. Posterior `P(Edge|Pass) = 0.09 / 0.225 = 0.40` (**40.0%** — still more likely false than true!).
2. `σ_ann = 0.0120 × √252 = 0.0120 × 15.8745 = 0.1905` (**19.05%**).
3. Drawdown `D = (50 - 35) / 50 = 30.00%`. Recovery required `= 0.30 / (1 - 0.30) = 3/7 = 42.86%`.
4. Mean `= (19 × 0.50% - 9.50%) / 20 = 0.00%`. Because the single extreme outlier sits far in the left tail, skewness is strongly **negative**.
5. `T = (2.0 / 0.80)² = (2.5)² = 6.25` years (over 6 full years!).
6. Cumulative simple: `(1.25)(0.80) - 1 = 1.00 - 1 = 0.00%`. Log returns: `ln(1.25) + ln(0.80) = +0.22314 - 0.22314 = 0.0000`. Both confirm break-even (`exp(0) - 1 = 0%`).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| --- | --- | --- | --- | --- | --- |
| 1. Why does sample variance divide by `N - 1` instead of `N`? | To make volatility larger for safety | To correct downward bias from estimating the mean from the same sample | Because markets are closed on weekends | To convert daily returns to annual | B |
| 2. Which strategy classically exhibits strong negative skewness? | Long OTM strangles | Systematic trend following | Short uncovered options / carry trades | Holding 91-day T-bills | C |
| 3. A return distribution with Excess Kurtosis = `+6.0` is best described as: | Platykurtic with thin tails | Perfectly Normal | Leptokurtic with fat extreme tails | Uniformly distributed | C |
| 4. Increasing sampling frequency from daily to 1-minute bars over a fixed 2-year window primarily improves the precision of: | Annualized mean return `μ` | Volatility `σ` | Long-run equity risk premium | Economic cycle length | B |
| 5. If a portfolio suffers a 40% Max Drawdown, what gain is required to reach its previous high-water mark? | 40.0% | 50.0% | 66.7% | 80.0% | C |
| 6. Log returns are additive across ______, whereas simple returns are additive across ______. | Assets; time | Time; assets | Equities; bonds | Volatility; skewness | B |
| 7. Which metric equals `CAGR / Max Drawdown`? | Sharpe Ratio | Recovery Factor | Calmar Ratio | Excess Kurtosis | C |

---

## Glossary

- **Annualized Volatility (`σ_ann`)**: Standard deviation scaled to a one-year horizon, classically `σ_daily × √252` under i.i.d. assumptions.
- **Bayes' Theorem**: Formal rule updating prior probability `P(E)` into posterior probability `P(E | B)` after observing evidence `B`.
- **Bessel's Correction**: Dividing sum of squared deviations by `N - 1` rather than `N` to obtain an unbiased sample variance estimator.
- **Calmar Ratio**: Compound annual growth rate (CAGR) divided by maximum drawdown.
- **Excess Kurtosis**: Fourth standardized moment minus 3; positive values indicate fat tails (leptokurtosis).
- **Leptokurtic**: A distribution with heavier extreme tails and a sharper peak than a Normal distribution.
- **Log Return**: Continuously compounded return `ln(P_t / P_{t-1})`, additive across time.
- **Max Drawdown (MDD)**: Largest peak-to-trough percentage decline of an equity curve over a period.
- **Recovery Factor**: Total cumulative net return divided by Max Drawdown.
- **Skewness**: Third standardized moment measuring asymmetry of a distribution's tails.
- **Standard Error of the Mean (SEM)**: Uncertainty around a sample mean estimate (`σ_ann / √T`), shrinking only with calendar years `T`.
- **Underwater Curve**: Time series of percentage distance below the running all-time equity high.

---

**Next:** [5.2 — Correlation, Covariance, OLS Regression, ANOVA & Cointegration](02-correlation-regression-timeseries.md)
