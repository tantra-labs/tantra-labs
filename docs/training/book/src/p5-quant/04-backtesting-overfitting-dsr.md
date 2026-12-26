# 5.4 — Backtesting Science, Biases, Walk-Forward, Monte Carlo & Deflated Sharpe

> **Part V:** Quantitative Analysis & Systematic Research  
> **Focus:** Eliminating Backtest Illusions, Walk-Forward Discipline, Resampling & Multiple-Testing Corrections  
> **PLO:** Audit strategies for the Seven Deadly Backtesting Sins, implement purged walk-forward validation and Monte Carlo drawdown stress tests, and reject false discoveries with the Deflated Sharpe Ratio (DSR).  
> **Prerequisites:** [5.1 — Probability & Fat Tails](01-probability-distributions-tails.md), [5.2 — OLS & Cointegration](02-correlation-regression-timeseries.md), [5.3 — Factors & IC/IR](03-factors-alpha-research.md).

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. Diagnose and eliminate the **Seven Deadly Sins of Backtesting** (look-ahead, survivorship, point-in-time lag, data-snooping, omitted costs, liquidity illusions, and trading the signal close).
2. Model full round-trip Indian and global **transaction cost drag** (brokerage, STT, exchange/SEBI fees, stamp duty, spread, and impact) in exact `Decimal`.
3. Design leak-free **Walk-Forward Validation** with **purging** and **embargoing** of overlapping label horizons.
4. Use **Monte Carlo trade-sequence resampling (bootstrap)** to estimate the true 95th-percentile distribution of Max Drawdowns rather than trusting one lucky historical path.
5. Apply **Bailey & López de Prado's Deflated Sharpe Ratio (DSR)** to adjust observed Sharpe ratios for multiple testing (`N` trials), track-record length, skewness, and kurtosis.

---

## Concept 1: The Seven Deadly Sins of Backtesting

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A backtest is a time machine—and time machines are dangerously easy to cheat with! Imagine taking a history quiz where you accidentally peeked at tomorrow's newspaper, skipped every empire that collapsed, and ignored the cost of feeding your army. You would score 100% on the practice quiz and fail instantly in real life.

Every blown-up quant strategy almost always commits at least one of the **Seven Deadly Sins**:
1. **Look-Ahead Bias (Repainting):** Using data that did not exist at decision time (e.g., normalizing with full-sample mean/std or reading day `t`'s High/Low before the close).
2. **Survivorship Bias:** Backtesting only today's NIFTY 500 constituents—ignoring bankrupt or delisted firms (Satyam, Jet Airways, DHFL) that your live rule would have happily bought on the way down!
3. **Point-in-Time (PIT) Fundamental Lag:** Using FY24 earnings on April 1 when the audited filing was actually published on May 25 (almost 2 months later!).
4. **Data-Snooping / Overfitting:** Tuning moving-average windows (`13` vs. `47`) until the historical equity curve looks smooth—memorizing noise instead of signal.
5. **Ignoring Transaction Costs:** Omitting brokerage, STT, stamp duty, GST, bid-ask spread, and market impact.
6. **Liquidity / Freeze-Quantity Illusion:** Assuming 100% fills at the closing print on thinly traded smallcaps or exceeding NSE F&O freeze quantities.
7. **Trading the Signal Close:** Computing your indicator using `Close_t` at 3:30 PM and pretending you simultaneously got filled at `Close_t`! Live execution happens at `Open_{t+1}` or `VWAP_{t+1}`.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
All-In Round-Trip Cost (c_RT):
  c_RT = Buy_Fees + Sell_Fees + Buy_Spread_Slip + Sell_Spread_Slip

Annual Cost Drag:
  Drag_ann = Round_Trips_Per_Year × c_RT
  Net_Alpha = Gross_Alpha - Drag_ann
```

Worked NSE equity delivery example:
- Statutory fees: STT `0.10%` buy + `0.10%` sell = `0.20%`; exchange/SEBI/stamp/GST ≈ `0.03%`.
- Market friction: half-spread + slippage `0.12%` per side = `0.24%` round-trip.
- Total round-trip cost `c_RT = 0.47%` (47 bps).
- A strategy with `+14.00%` gross return rebalancing twice monthly (`24` full round-trips/year) suffers `24 × 0.47% = 11.28%` annual drag, crushing net return down to `+2.72%`—below a risk-free T-bill!

```python
from decimal import Decimal

gross_ann_return = Decimal("0.1400")
stt_round_trip = Decimal("0.0020")
statutory_other = Decimal("0.0003")
spread_and_slip_rt = Decimal("0.0024")
round_trips_per_year = Decimal("24")

cost_per_rt = stt_round_trip + statutory_other + spread_and_slip_rt
annual_drag = round_trips_per_year * cost_per_rt
net_ann_return = gross_ann_return - annual_drag

print(f"RT Cost={cost_per_rt:.2%}, AnnualDrag={annual_drag:.2%}, Net={net_ann_return:.2%}")
# RT Cost=0.47%, AnnualDrag=11.28%, Net=2.72%
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Square-root market impact:** Slippage is NOT constant with size! Moving ₹1,00,000 in Reliance costs ~2 bps; moving ₹50,00,00,000 costs many times more because impact scales roughly with `σ × √(OrderQty / ADV)`. Always cap participation at `<= 5%–10%` of Average Daily Volume (ADV).
- **Split/dividend adjustment traps:** Backtesting raw unadjusted prices creates fake `-50%` crashes on 2-for-1 stock splits; conversely, checking nominal rupee filters (`price > ₹50`) on *back-adjusted* prices hides real penny stocks from 10 years ago. Keep both raw and split-adjusted series!

---

## Concept 2: Out-of-Sample Discipline, Walk-Forward, Purging & Embargo

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine training a pilot only on one sunny simulation, then grading them on the exact same sunny simulation. Of course they look like an ace! Instead, you train on 2018–2020 weather, freeze the settings, and test blind on 2021. Then roll forward: train on 2019–2021, test blind on 2022. That rolling exam is **Walk-Forward Validation**.

Now notice a sneaky leak: suppose your trading label predicts the *next 10 days* of return. If your training set ends on Dec 31 and your test set starts on Jan 1, the training label on Dec 28 already peeks at Jan 1–Jan 7 prices! **Purging** deletes overlapping training samples near the boundary, and **Embargoing** inserts a short cool-down buffer right after the test window so serially correlated volatility cannot leak back into training.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Walk-Forward Timeline (Rolling Windows):
  Fold 1: [=== Train Y1..Y3 ===] [Purge] [== Test Y4 ==] [Embargo]
  Fold 2:       [=== Train Y2..Y4 ===] [Purge] [== Test Y5 ==] [Embargo]
  Fold 3:             [=== Train Y3..Y5 ===] [Purge] [== Test Y6 ==]

Walk-Forward Efficiency (WFE):
  WFE = Mean(OOS Performance) / Mean(IS Performance)
  Rule of thumb: WFE >= 0.50 -> robust; WFE < 0.30 -> likely overfit!
```

Worked example across 3 rolling folds:
- Fold 1: IS Sharpe `1.80`, OOS Sharpe `1.10`.
- Fold 2: IS Sharpe `2.00`, OOS Sharpe `1.20`.
- Fold 3: IS Sharpe `1.60`, OOS Sharpe `0.94`.
- Mean IS = `1.80`, Mean OOS = `1.08` -> `WFE = 1.08 / 1.80 = 0.60` (60% retention — passes robustness screen!).

```python
from decimal import Decimal

is_sharpes = [Decimal("1.80"), Decimal("2.00"), Decimal("1.60")]
oos_sharpes = [Decimal("1.10"), Decimal("1.20"), Decimal("0.94")]

mean_is = sum(is_sharpes) / Decimal(len(is_sharpes))
mean_oos = sum(oos_sharpes) / Decimal(len(oos_sharpes))
wfe = mean_oos / mean_is

print(f"Mean IS={mean_is:.2f}, Mean OOS={mean_oos:.2f}, WFE={wfe:.2%}")
# Mean IS=1.80, Mean OOS=1.08, WFE=60.00%
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **The "Polluted OOS" sin:** The moment you run 40 tweaks, stare at the Out-of-Sample chart, and pick the tweak that looked best on OOS—your OOS just became In-Sample! Keep a sacred, sealed **holdout vault** touched ONLY once before live deployment.
- **K-Fold CV on time series:** Standard scikit-learn random K-Fold shuffles tomorrow's bars into today's training set, leaking future market regimes directly into your model. Always use chronological splits or Purged Combinatorial Cross-Validation!

---

## Concept 3: Monte Carlo Resampling & Bootstrap Drawdowns

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

History only happened **once**. Suppose you played 10 hands of blackjack, winning 6 and losing 4, and by sheer luck you never lost two hands in a row. Looking at your single equity chart, you conclude: "My worst possible losing streak is 1 hand!"

**Monte Carlo resampling** puts all your historical trade returns into a hat, shakes the hat, and deals out 1,000 alternative universes of the exact same trades in different orders (or draws with replacement via **bootstrap**). Suddenly you discover that in 1 out of 20 universes, all 4 losses land back-to-back! You size your capital for the **95th-percentile worst drawdown**, not the single lucky history you happened to witness.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Consider 10 trades: six wins (`+3%, +2%, +2%, +3%, +2%, +3%`) and four losses (`-2%` each):
- Terminal compounded wealth is identical regardless of order: `(1.03)³ × (1.02)³ × (0.98)⁴ - 1 = +6.96%`.
- Lucky alternating order: Max Drawdown = `2.00%`.
- Unlucky clustered order (4 losses in a row): `1 - (0.98)⁴ = 7.76%` — nearly **4× deeper** drawdown from the exact same trades!

```python
from decimal import Decimal


def equity_stats(trade_returns: list[Decimal]) -> tuple[Decimal, Decimal]:
    equity = Decimal("1")
    peak = equity
    max_dd = Decimal("0")
    for r in trade_returns:
        equity *= Decimal("1") + r
        if equity > peak:
            peak = equity
        dd = (peak - equity) / peak
        if dd > max_dd:
            max_dd = dd
    return equity - Decimal("1"), max_dd


lucky_order = [
    Decimal("0.03"), Decimal("0.02"), Decimal("0.02"), Decimal("-0.02"),
    Decimal("0.03"), Decimal("-0.02"), Decimal("0.02"), Decimal("-0.02"),
    Decimal("0.03"), Decimal("-0.02"),
]
unlucky_order = [
    Decimal("-0.02"), Decimal("-0.02"), Decimal("-0.02"), Decimal("-0.02"),
    Decimal("0.03"), Decimal("0.03"), Decimal("0.03"),
    Decimal("0.02"), Decimal("0.02"), Decimal("0.02"),
]

print("Lucky   (Ret, MaxDD):", [f"{x:.2%}" for x in equity_stats(lucky_order)])
print("Unlucky (Ret, MaxDD):", [f"{x:.2%}" for x in equity_stats(unlucky_order)])
# Lucky   (Ret, MaxDD): ['6.96%', '2.00%']
# Unlucky (Ret, MaxDD): ['6.96%', '7.76%']
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **IID shuffle breaks serial correlation:** If your strategy loses in clusters during high-volatility bear markets, shuffling individual daily returns destroys volatility clustering and *underestimates* true drawdown! Use **Block Bootstrap** (resampling contiguous 10- to 20-day blocks) to preserve crash regimes.
- **Bootstrap cannot invent unseen black swans:** Resampling 2013–2019 low-volatility trades will never generate a March 2020 `-35%` panic. Always pair bootstrap with parametric stress shocks.

---

## Concept 4: Multiple Testing & The Deflated Sharpe Ratio (DSR)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Hand 100 monkeys a coin each and ask them to flip it 10 times. On average, nobody flips 10 heads in a row—except one lucky monkey who flips 9 heads and immediately launches a hedge fund boasting a "90% accuracy track record"!

If you test `N = 100` parameter sets on historical data and report ONLY the best Sharpe ratio, you are showcasing the luckiest monkey. David Bailey and Marcos López de Prado (2014) created the **Deflated Sharpe Ratio (DSR)** to put that monkey on trial. DSR asks: "Given how many `N` trials you ran, how short your track record `T` is, and how negatively skewed and fat-tailed your returns are, what is the probability that your observed Sharpe genuinely beats the luckiest zero-skill monkey?"

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Multiple-Testing False-Positive Explosion (at 5% single-test α):
  P(>= 1 False Positive in N independent tests) = 1 - (1 - 0.05)^N
  For N = 50 trials: 1 - (0.95)^50 = 92.31% chance of a fake "winner"!

Expected Max Sharpe of N Zero-Skill Trials (Bailey & López de Prado):
  SR_0 ≈ σ_SR × [ (1 - γ)·Z⁻¹(1 - 1/N) + γ·Z⁻¹(1 - 1/(N·e)) ]
  where γ = 0.5772156649 (Euler-Mascheroni constant), σ_SR = std of trial SRs

Non-Normal Standard Error of Per-Period Observed Sharpe (SR_hat):
  SE(SR_hat) = √[ (1 - γ_3·SR_hat + ((γ_4 - 1) / 4)·SR_hat²) / (T - 1) ]
  where γ_3 = skewness, γ_4 = kurtosis (3 for Normal), T = # observations

Deflated Sharpe Ratio (DSR):
  z_DSR = (SR_hat - SR_0) / SE(SR_hat)
  DSR   = Φ(z_DSR)      [Gate: reject strategy unless DSR >= 0.95!]
```

Worked example: A quant tests dozens of parameter sets (`SR_0_monthly = 0.25`) and picks a strategy with `T = 61` monthly observations (`T - 1 = 60`), monthly `SR_hat = 0.40` (annualized `~1.39`), negative skewness `γ_3 = -1.5`, and fat-tailed kurtosis `γ_4 = 9.0`:
- Numerator of variance: `1 - (-1.5)(0.40) + ((9 - 1)/4)(0.40²) = 1 + 0.60 + 0.32 = 1.92` (nearly DOUBLE the Normal numerator `1.08`!).
- `SE(SR_hat) = √(1.92 / 60) = 0.1789`.
- `z_DSR = (0.40 - 0.25) / 0.1789 = 0.8385` -> `DSR = Φ(0.8385) ≈ 79.9%`!
- Because `79.9% < 95.0%`, **DSR rejects the strategy** even though its naive annualized Sharpe `1.39` looked impressive!

```python
from decimal import Decimal


def dsr_z_score(
    sr_hat: Decimal,
    sr_zero: Decimal,
    t_obs: Decimal,
    skew: Decimal,
    kurt: Decimal,
) -> Decimal:
    num = (
        Decimal("1")
        - (skew * sr_hat)
        + ((kurt - Decimal("1")) / Decimal("4")) * (sr_hat ** 2)
    )
    se_sr = (num / (t_obs - Decimal("1"))).sqrt()
    return (sr_hat - sr_zero) / se_sr


z_val = dsr_z_score(
    sr_hat=Decimal("0.40"),
    sr_zero=Decimal("0.25"),
    t_obs=Decimal("61"),
    skew=Decimal("-1.5"),
    kurt=Decimal("9.0"),
)
false_pos_50 = Decimal("1") - (Decimal("0.95") ** 50)
print(f"50-trial False-Positive Prob={false_pos_50:.2%}, z_DSR={z_val:.4f}")
# 50-trial False-Positive Prob=92.31%, z_DSR=0.8385 (Fails 1.645 -> 95% DSR gate!)
```

### Step 3: Break the Model (Edge Cases & Quant Myths)

- **Under-reporting `N`:** The single biggest loophole in DSR is research dishonesty—forgetting to log the 80 failed notebooks you deleted last Tuesday! Keep an immutable **research trial ledger** counting every parameter sweep and feature variant you ever tested.
- **Correlated trials (`N_eff < N`):** Testing 50 moving averages from 10 to 59 days is NOT 50 independent trials (they are highly correlated). Estimate *effective* independent trials `N_eff` via trial correlation clustering so you neither over-penalize nor under-penalize.

---

## Step 4: The Feynman Blank-Page Checkpoint

Teach these four ideas from memory on a blank page:

1. Name all Seven Deadly Sins of Backtesting and explain why "trading the signal close" silently adds phantom alpha.
2. Why does a strategy with 10-day forward return labels require both **purging** and **embargoing** in walk-forward validation?
3. How can two equity curves made from the exact same 100 trades have identical total profit yet a 3x different Max Drawdown?
4. Explain intuitively why negative skewness (`γ_3 < 0`) and high kurtosis (`γ_4 > 3`) *lower* your Deflated Sharpe Ratio even if your observed Sharpe stays unchanged.

```text
RAW STRATEGY IDEA
       │
       ├──► Audit 7 Deadly Sins (PIT Data, Delisted Firms, Next-Bar Fill, Full Costs)
       │
       ├──► Purged & Embargoed Walk-Forward (Compute WFE = OOS / IS)
       │
       ├──► Block-Bootstrap Monte Carlo (Check 95th-Percentile MaxDD)
       │
       └──► Deflated Sharpe Ratio Gate (Log ALL N Trials + Skew/Kurtosis)
              ├── DSR < 0.95 ──► REJECT (False Discovery!)
              └── DSR >= 0.95 ─► Paper Trade -> Small Live Capital
```

---

## Tantra Verification Lab

### Lab Goal

Combine `tantra.quant` (`returns`, `mean`, `std_dev`) and `tantra_examples` (`SampleInstruments`, `synthetic_bars`) to measure gross vs. cost-adjusted Sharpe, compute Walk-Forward Efficiency, and evaluate the Deflated Sharpe z-score in exact `Decimal`.

### Code

```python
from decimal import Decimal
from tantra_examples import SampleInstruments, synthetic_bars
from tantra.quant import mean, returns, std_dev

# 1. Generate synthetic daily series and split into IS (first 60%) / OOS (last 40%)
bars = synthetic_bars(SampleInstruments.INFY, count=100)
rets = returns([b.close for b in bars])

split = int(len(rets) * 60 // 100)
is_rets = rets[:split]
oos_rets = rets[split:]

# 2. Apply realistic round-trip friction on simulated daily active trades (10 bps/day drag)
daily_cost = Decimal("0.0005")
is_net = [r - daily_cost for r in is_rets]
oos_net = [r - daily_cost for r in oos_rets]

def ann_sharpe(series: list[Decimal]) -> Decimal:
    return (mean(series) / std_dev(series)) * Decimal("252").sqrt()

is_sr = ann_sharpe(is_net)
oos_sr = ann_sharpe(oos_net)

# 3. Compute non-normal SE and DSR z-score for OOS net returns
n_oos = Decimal(len(oos_net))
mu_o = mean(oos_net)
sig_o = std_dev(oos_net)
z_o = [(r - mu_o) / sig_o for r in oos_net]
skew_o = sum(z ** 3 for z in z_o) / n_oos
kurt_o = sum(z ** 4 for z in z_o) / n_oos
sr_per_bar = mu_o / sig_o
sr_zero_bar = Decimal("0.08")
se_sr = (
    (Decimal("1") - skew_o * sr_per_bar + ((kurt_o - Decimal("1")) / Decimal("4")) * (sr_per_bar ** 2))
    / (n_oos - Decimal("1"))
).sqrt()
z_dsr = (sr_per_bar - sr_zero_bar) / se_sr

print(f"IS Net Sharpe={is_sr:.2f}, OOS Net Sharpe={oos_sr:.2f}")
print(f"OOS Skew={skew_o:.2f}, Kurt={kurt_o:.2f}, z_DSR={z_dsr:.2f}")
```

Run the dedicated Tantra backtesting & validation suite to verify every pillar in production code:
- `python tantra-examples/examples/10_walkforward_optimization.py`
- `python tantra-examples/examples/backtesting/02_cost_modeling.py`
- `python tantra-examples/examples/backtesting/04_walk_forward.py`
- `python tantra-examples/examples/backtesting/05_monte_carlo.py`
- `python tantra-examples/examples/optimizer/03_deflated_sharpe_analysis.py`

### Expected Output

- Exact `Decimal` IS vs. OOS net Sharpe comparison illustrating sensitivity to daily friction (`5 bps/day` = `~12.6%` annualized drag!).
- Non-normal `z_DSR` cleanly flagging whether OOS performance clears the `1.645` (`95%` one-sided) gate.

### Perturbation Challenge

Increase `daily_cost` from `Decimal("0.0005")` to `Decimal("0.0015")` and record the turnover breakeven threshold where net Sharpe turns negative.

### Hand-in Checklist

- [ ] Executed all 5 reference Tantra validation scripts (`02_cost_modeling.py`, `04_walk_forward.py`, `05_monte_carlo.py`, `10_walkforward_optimization.py`, `03_deflated_sharpe_analysis.py`).
- [ ] Audited all code for zero `float` literals and zero look-ahead leakage.
- [ ] Logged trial count `N` before computing `z_DSR`.

---

## Practice Problems

1. **Cost Drag:** A strategy generates `+18.0%` gross annual return with `40` full portfolio round-trips per year. All-in round-trip cost (STT + fees + spread + impact) is `0.35%`. What is the net annual return?
2. **Multiple-Testing Probability:** You test `N = 20` independent random parameter sets at the `5%` significance level. What is the probability that *at least one* passes purely by luck?
3. **Walk-Forward Efficiency:** Across 4 rolling folds, average In-Sample return is `+24.0%` and average Out-of-Sample return is `+6.0%`. Compute `WFE`. Should you deploy live?
4. **Monte Carlo Clustering:** A system has fixed per-trade loss of `-3.0%`. If an unlucky Monte Carlo path hits 5 consecutive losses, what is the resulting compounded drawdown?
5. **DSR Variance Sensitivity:** A strategy has monthly `SR_hat = 0.50` over `T = 49` months (`T - 1 = 48`). Compute `SE(SR_hat)` first under Normality (`γ_3 = 0, γ_4 = 3`), then under crash-prone returns (`γ_3 = -2.0, γ_4 = 11.0`). How much larger is the non-normal standard error?

### Solutions

1. Annual cost drag `= 40 × 0.35% = 14.0%`. Net annual return `= 18.0% - 14.0% = +4.0%`.
2. `P(>=1 false positive) = 1 - (0.95)^20 = 1 - 0.3585 = 64.15%`.
3. `WFE = 6.0% / 24.0% = 0.25` (**25%**). Since `WFE < 0.30`, the strategy is heavily overfit—do **not** deploy!
4. `1 - (0.97)^5 = 1 - 0.858734 = 14.13%` drawdown.
5. Normal: `num = 1 + 0.5(0.25) = 1.125`, `SE = √(1.125 / 48) = 0.1531`. Crash-prone: `num = 1 - (-2)(0.5) + ((11-1)/4)(0.25) = 1 + 1.0 + 0.625 = 2.625`, `SE = √(2.625 / 48) = 0.2339` — **52.8% wider uncertainty**!

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| --- | --- | --- | --- | --- | --- |
| 1. Testing a strategy only on current NIFTY 500 stocks while ignoring delisted companies is an example of: | Look-ahead bias | Survivorship bias | Embargo bias | Liquidity bias | B |
| 2. Using FY24 financial statements on April 1 before they are publicly filed on May 25 violates: | Point-in-Time (PIT) integrity | Bessel's correction | Markowitz optimality | Stationarity | A |
| 3. Why must overlapping training labels near a walk-forward boundary be purged? | To speed up Python | To prevent future test-window price information from leaking into training labels | To reduce STT | To inflate Sharpe | B |
| 4. What does Monte Carlo trade-sequence resampling primarily reveal? | True future expected return | The distribution of possible Max Drawdowns across alternative orderings | Exact company earnings | Risk-free interest rates | B |
| 5. Which bootstrap method best preserves volatility clustering and losing-streak regimes? | Single-bar IID shuffle | Block bootstrap | Mean imputation | Winsorization | B |
| 6. Which inputs are required by the Deflated Sharpe Ratio (DSR)? | Only annual return | Only beta and alpha | Observed Sharpe, number of trials `N`, sample length `T`, skewness, and kurtosis | Only turnover and STT | C |
| 7. Executing a trade at `Close_t` using a signal computed from `Close_t` is called: | Walk-forward validation | Trading the signal close (unrealistic fill bias) | Embargoing | Risk parity | B |

---

## Glossary

- **Block Bootstrap**: Resampling contiguous time blocks of returns to preserve serial correlation and volatility regimes.
- **Data-Snooping**: Searching through many hypotheses on the same dataset until noise masquerades as statistical significance.
- **Deflated Sharpe Ratio (DSR)**: Probability that an observed Sharpe exceeds the expected maximum Sharpe from `N` zero-skill trials, adjusted for `T`, skewness, and kurtosis.
- **Embargo**: Mandatory exclusion gap placed immediately after a test set before subsequent training observations resume.
- **Look-Ahead Bias**: Accidental inclusion of future information unavailable at the timestamp a trading decision was made.
- **Point-in-Time (PIT) Data**: Historical records stamped with the exact date information became publicly available (preventing restatement/filing-lag leakage).
- **Purging**: Removing training observations whose forward return labels overlap with the test window.
- **Survivorship Bias**: Distortion caused by excluding failed, delisted, or merged securities from a historical test universe.
- **Walk-Forward Efficiency (WFE)**: Ratio of out-of-sample performance to in-sample performance across rolling validation folds.
- **Walk-Forward Validation**: Sequential train-then-test evaluation rolling forward through time to mimic live re-optimization.

---

**Next:** [5.5 — Quantitative Risk & Portfolio Math: Markowitz, VaR/CVaR, Kelly & Risk Parity](05-quant-risk-portfolio-math.md)
