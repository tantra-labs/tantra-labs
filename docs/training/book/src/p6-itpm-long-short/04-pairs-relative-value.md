# 6.4 — Pairs Trading, Sector Relative Value & Cointegrated Spreads

> **Part VI:** Institutional Trading Process & Long-Short Execution (ITPM Core)
> **Focus:** Fundamental intra-sector relative value, cointegrated statistical pairs, rolling OLS hedge ratios, vol-matching vs. beta-matching, and structural pair blowups
> **PLO:** Design, size, and risk-manage both fundamental sector relative-value trades and cointegrated statistical spreads without falling prey to regime breaks
> **Prerequisites:** [6.3 — Long-Short Book Architecture: Gross/Net Exposure, Alpha vs. Beta & Shorting](03-long-short-book-mechanics.md), [5.2 — Correlation, Covariance, OLS Regression, ANOVA & Cointegration](../p5-quant/02-correlation-regression-timeseries.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. **Construct Fundamental Sector Relative Value (ITPM Core) pairs** — pairing a compounding sector leader against a structurally impaired intra-sector peer to strip out shared macro, regulatory, and commodity shocks.
2. **Build a leak-free Statistical Pairs Trading engine** using rolling OLS hedge ratios, Engle-Granger cointegration gates, Ornstein-Uhlenbeck half-life, and spread z-score entry/exit rules (`|z| > 2.0`, exit `|z| < 0.5`).
3. **Compare Beta-Matching vs. Volatility-Matching leg sizing** so neither leg hijacks the pair's P&L variance.
4. **Diagnose and defend against pair blowups** — structural regime shifts, M&A takeover gaps on the short leg, regulatory asymmetry, and hidden factor drift — using time-stops and fundamental vetoes.
5. **Run a Decimal-exact pairs spread & z-score monitor** and cross-check Tantra's reference pairs and sector relative-value scripts.

---

## 1. Fundamental Sector Relative Value (ITPM Core)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine two rival ice-cream shops sitting directly across the street from each other on Marine Drive. Shop A has fresh ingredients, fast service, zero debt, and a loyal crowd. Shop B has broken freezers, rude staff, and a huge bank loan.

If you only buy shares in Shop A, a freak 3-month monsoon could ruin ice-cream sales across the entire city and still make you lose money! Instead, you **go Long Shop A and Short Shop B simultaneously**. Now you do not care whether it rains or shines:
- If summer hits, Shop A booms `+25%` while broken Shop B barely crawls `+5%` -> You make **`+20%`**!
- If a monsoon hits, Shop A dips `-4%` while debt-loaded Shop B plunges `-14%` -> You make **`+10%`**!

That is **Fundamental Sector Relative Value** — the crown jewel of institutional long-short desks. By pairing a rising-ROIC winner against a decaying peer *inside the exact same industry* (e.g., strong private-sector Indian bank vs. stressed high-GNPA lender, or top digital-led IT exporter vs. legacy-heavy laggard), you surgically remove shared interest-rate, FX, crude, and sector-multiple risk and isolate pure **business-quality divergence**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For an equal-notional fundamental pair (`Notional = N` on each leg):

```text
Pair_PnL       = N × R_Long - N × R_Short = N × (R_Long - R_Short)
Return_on_Base = R_Long - R_Short            (measured on 1-leg equity N)
Return_on_Gross= (R_Long - R_Short) / 2      (measured on 2N gross exposure)
```

Worked RBI Rate-Shock Example:
- RBI unexpectedly hikes rates by `+50 bps`; Bank Nifty falls `-8.00%`.
- Long Quality Private Bank A (`₹10,00,000`): strong CASA deposit franchise -> falls only `-4.00%` (`+4.00%` relative alpha).
- Short Stressed Lender B (`₹10,00,000`): wholesale-funded, `5.4%` GNPA -> falls `-14.00%` (`-6.00%` relative alpha).

```python
from decimal import Decimal, ROUND_HALF_UP

notional_per_leg = Decimal("1000000")
r_long = Decimal("-0.04")   # Bank A: -4%
r_short = Decimal("-0.14")  # Lender B: -14%

long_pnl = notional_per_leg * r_long
short_pnl = -notional_per_leg * r_short
net_pnl = long_pnl + short_pnl
ret_on_base = (net_pnl / notional_per_leg) * Decimal("100")
ret_on_gross = (net_pnl / (Decimal("2") * notional_per_leg)) * Decimal("100")

q2 = Decimal("0.01")
print(f"Long Leg PnL   : ₹{long_pnl.quantize(q2, ROUND_HALF_UP):>+10,.2f}")
print(f"Short Leg PnL  : ₹{short_pnl.quantize(q2, ROUND_HALF_UP):>+10,.2f}")
print(f"Net Pair PnL   : ₹{net_pnl.quantize(q2, ROUND_HALF_UP):>+10,.2f}")
print(f"Return on Base : {ret_on_base.quantize(q2, ROUND_HALF_UP):>+6.2f}% | Return on Gross: {ret_on_gross.quantize(q2, ROUND_HALF_UP):>+6.2f}%")
```

Output:
```text
Long Leg PnL   : ₹-40,000.00
Short Leg PnL  : ₹+140,000.00
Net Pair PnL   : ₹+100,000.00
Return on Base : +10.00% | Return on Gross:  +5.00%
```

Even though the banking sector tumbled `-8%`, the pair earned **`+₹1,00,000`** (`+10.00%` on base capital) because the shared RBI macro shock cancelled out!

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Myth: "Any two companies in the same Nifty sector index make a clean pair."**
  *Reality:* Look beneath the sector label! Pairing an IT services firm heavily exposed to US retail banks against an ER&D automotive tech firm leaves huge hidden vertical risk. Pairing an upstream oil producer (ONGC) against a downstream refiner/OMCs (BPCL) is *not* crude-neutral — crude moves them in *opposite* directions!
- **Convergence vs. Divergence:** Fundamental Relative Value is usually a **divergence / trend trade** (the winner keeps taking market share from the loser over quarters), whereas statistical pairs trading is a **mean-reversion trade**. Never confuse the two!

---

## 2. Statistical Pairs Trading & Cointegrated Spreads

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Recall the classic "drunk and her dog" metaphor from Chapter 5.2: two friends walking randomly across a park might wander miles apart (**correlation can break**, prices are non-stationary). But a drunk walker holding her dog on a 10-foot leash (**cointegration**) can wander anywhere in the city while the distance between them always snaps back within 10 feet!

In **Statistical Pairs Trading**, we look for two economically linked stocks (e.g., two large Indian private banks or two cement majors) whose prices are bound by an economic leash (cointegration). Whenever temporary institutional flow stretches the leash far beyond normal (`|z-score| > 2.0`), we short the stretched winner and buy the lagging twin, then close the trade once the leash snaps back toward the middle (`|z-score| < 0.5`).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

**Step A — Leak-Free Rolling OLS Hedge Ratio (`beta_t`):**
Never estimate `beta` across the full historical dataset (that is **look-ahead bias**!). Compute `beta_t` strictly on a trailing rolling window `[t - W, t - 1]`:

```text
Price Spread :  S_t = P_B,t - beta_t × P_A,t
Log Spread   :  s_t = ln(P_B,t) - beta_t × ln(P_A,t)   (preferred for multi-year scale invariance)

Rolling Z-Score (trailing mean mu_S, trailing std sigma_S):
    z_t = (S_t - mu_S) / sigma_S

Trading Rules:
    z_t > +2.0  -> SHORT Spread (Short 1 unit of B, Long beta_t units of A)
    z_t < -2.0  -> LONG  Spread (Long  1 unit of B, Short beta_t units of A)
    |z_t| < 0.5 -> EXIT  (Mean reversion harvested)
    |z_t| > 4.0 -> STOP  (Potential structural break!)
```

**Step B — Cointegration Gate & Ornstein-Uhlenbeck Half-Life:**
Before trading any spread, verify stationarity via the Engle-Granger ADF test (`p-value < 0.05`) and estimate mean-reversion speed by regressing `ΔS_t = alpha + lambda × S_{t-1} + eps_t` (requires `lambda < 0`):

```text
Half-Life (trading days):  t_half = -ln(2) / lambda
```

If `lambda = -0.0693`, then `t_half = -0.693147 / (-0.0693) = 10.00` trading days — ideal! (Too short `< 2d` gets eaten by friction; too long `> 60d` ties up capital with high regime-break risk.)

```python
from decimal import Decimal, ROUND_HALF_UP

# Concrete spread & OU half-life calculation
p_b = Decimal("1220")
p_a = Decimal("600")
beta = Decimal("1.80")
mu_s = Decimal("100")
sigma_s = Decimal("16")

s_t = p_b - beta * p_a                 # 1220 - 1080 = 140
z_t = (s_t - mu_s) / sigma_s           # (140 - 100) / 16 = +2.50

# Entry: Short 100 units of B, Long 180 units of A
units_b = Decimal("100")
units_a = units_b * beta               # 180 shares
# Exit when spread mean-reverts to 104 (z = +0.25 < 0.5)
s_exit = Decimal("104")
gross_profit = units_b * (s_t - s_exit)

# Ornstein-Uhlenbeck half-life
lam = Decimal("-0.0693")
ln_2 = Decimal("2").ln()
half_life = (-ln_2 / lam).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

print(f"Spread S_t: ₹{s_t} | Z-Score: {z_t:+.2f} -> Action: SHORT SPREAD (Short {units_b} B, Long {units_a:.0f} A)")
print(f"Exit @ S=₹{s_exit} (z=+0.25) -> Gross Pair Profit: ₹{gross_profit:,.2f}")
print(f"OU Half-Life (lambda={lam}): {half_life} trading days")
```

Output:
```text
Spread S_t: ₹140 | Z-Score: +2.50 -> Action: SHORT SPREAD (Short 100 B, Long 180 A)
Exit @ S=₹104 (z=+0.25) -> Gross Pair Profit: ₹3,600.00
OU Half-Life (lambda=-0.0693): 10.00 trading days
```

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Myth: "High return correlation (`rho = 0.90`) means the pair is safe to mean-revert."**
  *Reality:* Correlation measures *short-term co-movement*, NOT whether the price gap reverts! Two stocks can move together 90% of days while Stock B outperforms Stock A by `0.15%` every day — drifting steadily apart forever. Always require **cointegration** (stationary residuals), never raw correlation.
- **Look-Ahead Bias in Backtests:** Computing a single OLS `beta` and full-sample `mu_S, sigma_S` over 2020–2025 makes *every* pair backtest look like a Sharpe-3.5 money machine because you secretly knew the future mean. Always use strictly causal rolling windows!

---

## 3. Beta-Matching vs. Volatility-Matching Pairs

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine putting a 100 kg sumo wrestler on one side of a seesaw and a 35 kg child on the other. Even though it is "one person on each side," the seesaw is hopelessly lopsided — the sumo wrestler controls every single move!

The same mistake happens when traders put **equal rupees (`₹10L` vs. `₹10L`)** into a quiet large-cap stock (`20%` volatility) paired against a jumpy mid-cap stock (`40%` volatility). The jumpy stock swings twice as hard — which means it contributes **`4×` more variance (`80%` of the pair's risk!)**. You do not own a balanced pair; you basically own a naked bet on the volatile leg!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

There are two institutional ways to balance legs:
1. **Beta-Matching (`Notional_A × beta_A = Notional_B × beta_B`):** Guarantees `0` exposure to the Nifty 50 index. Best for **fundamental macro-neutral relative value**.
2. **Volatility-Matching (`Notional_A × sigma_A = Notional_B × sigma_B`):** Guarantees each leg contributes equal standalone rupee volatility. Best for **statistical mean-reversion pairs** when idiosyncratic vols differ sharply.

For total gross pair budget `G = ₹15,00,000`, `sigma_A = 20%`, `sigma_B = 40%`:

```text
Notional_A = G × sigma_B / (sigma_A + sigma_B) = 15,00,000 × 0.40 / 0.60 = ₹10,00,000
Notional_B = G × sigma_A / (sigma_A + sigma_B) = 15,00,000 × 0.20 / 0.60 = ₹ 5,00,000
Standalone Rupee Vol_A = ₹10,00,000 × 0.20 = ₹2,00,000
Standalone Rupee Vol_B = ₹ 5,00,000 × 0.40 = ₹2,00,000   (Exact 50/50 risk parity!)
```

```python
from decimal import Decimal, ROUND_HALF_UP

def vol_match_pair(
    gross_budget: Decimal,
    sigma_a: Decimal,
    sigma_b: Decimal,
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    n_a = (gross_budget * sigma_b / (sigma_a + sigma_b)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    n_b = (gross_budget * sigma_a / (sigma_a + sigma_b)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    vol_a = (n_a * sigma_a).quantize(Decimal("0.01"), ROUND_HALF_UP)
    vol_b = (n_b * sigma_b).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return n_a, n_b, vol_a, vol_b

na, nb, va, vb = vol_match_pair(Decimal("1500000"), Decimal("0.20"), Decimal("0.40"))
print(f"Leg A (20% vol): Notional ₹{na:,.2f} -> Annual Vol ₹{va:,.2f}")
print(f"Leg B (40% vol): Notional ₹{nb:,.2f} -> Annual Vol ₹{vb:,.2f}")
```

Output:
```text
Leg A (20% vol): Notional ₹1,000,000.00 -> Annual Vol ₹200,000.00
Leg B (40% vol): Notional ₹500,000.00 -> Annual Vol ₹200,000.00
```

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Trade-Off Warning:** Volatility-matching a `20%`-vol stock against a `40%`-vol stock gives `₹10L` long vs. `₹5L` short (`+₹5L` net dollar tilt). Check whether that creates unintended market beta! If the high-vol stock *also* has `2×` the beta, vol-matching and beta-matching happen to agree cleanly; if not, keep pairs within similar volatility bands (`sigma_B / sigma_A <= 1.5×`).

---

## 4. When Pairs Blow Up (Regime Breaks & Takeover Gaps)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Why did some of the smartest quant physicists on Wall Street lose billions in pairs trading? Because a leash only holds until **the leash snaps**! Suppose you are short Stock B and long Stock A because their spread hit `z = +3.0`. A blind robot thinks *"Awesome! Now it's at `z = +5.0`, let me double down!"* What the robot does not know is that Stock A just suffered an RBI lending ban — or a private-equity fund just launched a `+40%` buyout offer for Stock B!

In pairs trading, **the biggest z-scores are often NOT juicy bargains — they are broken regimes**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Quantify a classic **M&A Takeover Blowup** on the short leg:
- Long 500 shares of A at `₹1,000` (`₹5,00,000`); Short 1,000 shares of B at `₹500` (`₹5,00,000`); Gross = `₹10,00,000`.
- Overnight, a strategic acquirer bids `₹700` (`+40%`) for B; sympathy buying lifts A only `+3%` to `₹1,030`.

```python
from decimal import Decimal

long_pnl = Decimal("500") * (Decimal("1030") - Decimal("1000"))
short_pnl = Decimal("1000") * (Decimal("500") - Decimal("700"))
net_pnl = long_pnl + short_pnl
pct_of_gross = (net_pnl / Decimal("1000000")) * Decimal("100")

print(f"Long A PnL   : ₹{long_pnl:>+10,.2f}")
print(f"Short B PnL  : ₹{short_pnl:>+10,.2f}")
print(f"Net Pair PnL : ₹{net_pnl:>+10,.2f} ({pct_of_gross:+.2f}% of gross overnight!)")
```

Output:
```text
Long A PnL   : ₹+15,000.00
Short B PnL  : ₹-200,000.00
Net Pair PnL : ₹-185,000.00 (-18.50% of gross overnight!)
```

### Step 3: Break the Model (The 4 Mandatory Pair Survival Rules)

Never deploy a statistical or relative-value pair without all four institutional guardrails:
1. **Fundamental Sanity Veto:** Never mean-revert a pair purely on `|z| > 2` after an earnings miss, fraud allegation, regulatory sanction, or M&A rumor on either leg.
2. **Hard Z-Score / Spread Stop:** Cut the pair unconditionally if `|z|` breaches `3.5–4.0` or loss hits `1R`. Never martyr-average a diverging spread!
3. **Time-Stop (`2×` to `3×` Half-Life):** If the estimated OU half-life is `10` days and the spread has not reverted after `25–30` trading days, the cointegration relationship has decayed — exit flat.
4. **Never Pair-Leverage to Infinity:** Because pairs look low-volatility in calm months, traders often lever them `5×` to `8×` — turning one `-18.5%` takeover gap into a fatal `-90%` portfolio wipeout. Cap single-pair gross exposure!

---

## Step 4: The Feynman Blank-Page Checkpoint

Teach these four concepts back on a blank page:

1. **Ice-Cream Shop Analogy:** How does a fundamental intra-sector pair make money during *both* a sector boom and a sector crash?
2. **Correlation vs. Cointegration:** Why can two stocks with `0.90` daily return correlation still blow up a mean-reversion pairs trader?
3. **Seesaw Sizing:** Show why putting `₹10L` into a `20%`-vol stock and `₹10L` into a `40%`-vol stock is NOT a balanced pair, and compute the exact vol-matched weights.
4. **The Four Pair Guardrails:** List the four non-negotiable survival rules that stop a regime break or M&A buyout from wiping out a pairs desk.

### Statistical & Fundamental Pair Lifecycle

```text
  [Economic Link Check] -> Same Sector / Shared Drivers? --(NO)--> REJECT
            | (YES)
            v
  [Cointegration Gate]  -> Rolling ADF p < 0.05 & Half-Life 5-30d? --(NO)--> Fundamental RV Only
            | (YES)
            v
  [Causal Rolling OLS]  -> Compute beta_t, S_t, z_t on trailing window ONLY
            |
            v
  [Fundamental Veto]    -> Any M&A / Fraud / Regulatory Shock? --(YES)--> STAND ASIDE
            | (NO)
            v
  [Entry & Sizing]      -> |z| > 2.0, Vol/Beta-Matched Legs, Hard Stop (|z|>4 or 1R)
            |
            v
  [Exit Trigger]        -> |z| < 0.5 (Profit) OR Time-Stop (> 2.5 × Half-Life) OR Stop-Loss
```

---

## Tantra Verification Lab

### Lab Goal
Implement a strictly causal (zero look-ahead) `decimal.Decimal` rolling spread and z-score generator for a synthetic cointegrated pair, and inspect Tantra's runnable examples at `tantra-examples/examples/stocksharp/01_pairs_trading.py` and `tantra-examples/examples/screening/09_sector_relative_value.py`.

### Lab Code
```python
from decimal import Decimal, ROUND_HALF_UP

def decimal_mean_std(values: list[Decimal]) -> tuple[Decimal, Decimal]:
    n = Decimal(len(values))
    mean = sum(values, Decimal("0")) / n
    var = sum(((x - mean) ** 2 for x in values), Decimal("0")) / (n - Decimal("1"))
    return mean, var.sqrt()

def run_causal_pair_signals(
    prices_a: list[Decimal],
    prices_b: list[Decimal],
    beta: Decimal,
    window: int = 5,
    entry_z: Decimal = Decimal("2.0"),
    exit_z: Decimal = Decimal("0.5"),
) -> list[tuple[int, Decimal, Decimal, str]]:
    """Compute spread z-scores strictly from trailing window [t-window, t-1]."""
    spreads = [pb - beta * pa for pa, pb in zip(prices_a, prices_b)]
    signals: list[tuple[int, Decimal, Decimal, str]] = []
    position = "FLAT"
    q2 = Decimal("0.01")

    for t in range(window, len(spreads)):
        hist = spreads[t - window : t]  # Strictly causal: excludes t
        mu, sd = decimal_mean_std(hist)
        z = (spreads[t] - mu) / sd if sd > Decimal("0") else Decimal("0")

        if position == "FLAT":
            if z > entry_z:
                position = "SHORT_SPREAD"
            elif z < -entry_z:
                position = "LONG_SPREAD"
        elif abs(z) < exit_z:
            position = "FLAT"

        signals.append((t, spreads[t].quantize(q2, ROUND_HALF_UP), z.quantize(q2, ROUND_HALF_UP), position))
    return signals

# Synthetic pair around S = P_B - 1.5 * P_A ~ 50, then widens and reverts
pa = [Decimal(x) for x in ["100", "102", "101", "103", "100", "100", "100", "100"]]
pb = [Decimal(x) for x in ["200", "202", "203", "204", "201", "212", "207", "202"]]

for day, sp, z, pos in run_causal_pair_signals(pa, pb, beta=Decimal("1.5"), window=5):
    print(f"Day {day} | Spread: ₹{sp:>6} | Z: {z:>+6} | State: {pos}")
```

### Expected Output
```text
Day 5 | Spread: ₹ 62.00 | Z: +11.38 | State: SHORT_SPREAD
Day 6 | Spread: ₹ 57.00 | Z:  +0.82 | State: SHORT_SPREAD
Day 7 | Spread: ₹ 52.00 | Z:  -0.42 | State: FLAT
```

Notice Day 5 spikes from the trailing `~50` equilibrium to `62` (`z = +11.38`), triggering `SHORT_SPREAD`; Day 6 stays open at `z = +0.82`; Day 7 reverts to `52` (`z = -0.42`, `|z| < 0.5`), closing `FLAT` for a `+₹10.00` per-unit mean-reversion gain!

### Perturbation Challenge
1. Add a hard stop-loss gate `stop_z = Decimal("4.0")`: notice that Day 5's `+11.38` spike would immediately be flagged as a **potential regime break / news shock** rather than an automatic blind entry! Modify the entry logic to require `entry_z < abs(z) <= stop_z` (`2.0 < |z| <= 4.0`).
2. Add a `max_holding_days = 15` time-stop counter to force exit `FLAT` even if `|z|` stays above `0.5`.

### Hand-in Checklist
- [ ] All spread, mean, standard deviation, and z-score math uses `decimal.Decimal` (zero floats).
- [ ] Verified trailing window strictly excludes bar `t` (zero look-ahead bias).
- [ ] Reviewed `tantra-examples/examples/stocksharp/01_pairs_trading.py` and `tantra-examples/examples/screening/09_sector_relative_value.py`.

---

## Practice Problems

1. **Intra-Sector Relative Value:** You go Long `₹12,00,000` of a leading Indian Pharma exporter (up `+11.00%`) and Short `₹12,00,000` of an FDA-warning-hit peer (down `-7.00%`). Compute Long P&L, Short P&L, Net P&L, Return on Base (`₹12L`), and Return on Gross (`₹24L`).
2. **Spread & Z-Score Entry:** Stock B trades at `₹950`, Stock A trades at `₹400`, rolling OLS `beta = 2.00`. Trailing 60-day spread mean is `₹120` with standard deviation `₹12`. Compute `S_t`, `z_t`, and the exact trade direction (Long or Short which leg?).
3. **OU Half-Life Filter:** Pair 1 has mean-reversion coefficient `lambda = -0.0462`; Pair 2 has `lambda = -0.0080`. Compute the exact half-life in trading days for both (`ln(2) ≈ 0.6931`). Which pair fits a 1-to-3 month institutional desk better?
4. **Volatility-Matched Sizing:** You allocate `₹24,00,000` gross notional to a pair where `sigma_A = 18%` and `sigma_B = 30%`. Compute the vol-matched rupee notional for Leg A and Leg B and verify that both legs carry identical standalone rupee volatility.
5. **Pair Blowup Audit:** A quant desk levers a "low-vol" bank pair `6×` on `₹50,00,000` equity (`₹1.50 Cr` Long Bank A, `₹1.50 Cr` Short Bank B). Bank B receives a surprise `+25%` merger buyout offer while Bank A rises `+2%`. Compute the rupee loss and percentage hit to desk equity.

### Solutions

1. Long P&L = `+₹1,32,000`; Short P&L = `+₹84,000`; Net P&L = `+₹2,16,000`.
   - Return on Base = `2,16,000 / 12,00,000 = +18.00%`.
   - Return on Gross = `2,16,000 / 24,00,000 = +9.00%`.
2. `S_t = 950 - 2.00 × 400 = ₹150.00`. `z_t = (150 - 120) / 12 = +2.50`. Since `z > +2.0`, **Short the spread**: Short 1 unit of Stock B and Long `2.00` units of Stock A.
3. - Pair 1: `t_half = -0.693147 / (-0.0462) = 15.00` trading days (fits a 1–3 month horizon cleanly).
   - Pair 2: `t_half = -0.693147 / (-0.0080) = 86.64` trading days (nearly 4.5 months just to revert halfway — too slow and exposed to regime drift).
4. `Notional_A = 24,00,000 × 0.30 / (0.18 + 0.30) = 24,00,000 × 0.30 / 0.48 = ₹15,00,000`.
   - `Notional_B = 24,00,000 × 0.18 / 0.48 = ₹9,00,000`.
   - Check standalone vol: `15L × 0.18 = ₹2,70,000`; `9L × 0.30 = ₹2,70,000` (exact match!).
5. Long P&L = `1.50 Cr × (+0.02) = +₹3,00,000`. Short P&L = `-1.50 Cr × (+0.25) = -₹37,50,000`. Net P&L = `-₹34,50,000`, wiping out **`-69.00%`** of desk equity in a single overnight headline!

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. What is the main advantage of pairing a sector leader (Long) against a weak peer (Short) in the *same* industry? | Zero brokerage | Strips out shared macro, commodity, and sector-multiple shocks | Guarantees cointegration | Eliminates single-stock news risk | B |
| 2. Why must the OLS hedge ratio `beta` in a statistical pairs backtest be estimated on a rolling trailing window? | Faster execution | Prevents look-ahead bias from leaking future prices into past signals | Reduces borrow fees | Forces `beta = 1` | B |
| 3. Which statistical test verifies that a spread mean-reverts rather than merely moving in the same daily direction? | Pearson correlation | Engle-Granger cointegration / ADF stationarity test | Moving-average crossover | P/E ratio screen | B |
| 4. If `S_t = P_B - beta·P_A` has `z_t = -2.4`, what is the standard mean-reversion trade? | Short B, Long A | Long B, Short A | Short both | Buy index futures | B |
| 5. In a pair with `sigma_A = 15%` and `sigma_B = 45%`, what happens if you allocate equal rupees to both legs? | Risk is 50/50 | Leg B dominates variance and hijacks pair P&L | Spread cannot diverge | Market beta equals zero | B |
| 6. What is the purpose of a time-stop calibrated to `2.5 ×` OU half-life? | Maximize brokerage | Exit trades whose cointegration relationship has quietly decayed | Increase leverage | Avoid dividend dates | B |
| 7. Which event is the classic overnight catastrophe for statistical pairs books? | Normal 1% market move | Surprise M&A buyout at a premium on the short leg | Minor RBI commentary | Contango rollover | B |

---

## Glossary

- **Beta-Matching**: Sizing pair legs inversely to their market betas (`N_A·β_A = N_B·β_B`) so the pair carries zero first-order index exposure.
- **Cointegration**: A statistical property where two non-stationary price series share a stable linear combination (`S_t = P_B - β·P_A`) that is stationary and mean-reverting.
- **Fundamental Sector Relative Value**: Longing a high-quality, accelerating leader against a deteriorating peer in the same industry to harvest pure business-quality divergence.
- **Hedge Ratio (`beta`)**: The number of units of Leg A paired against 1 unit of Leg B in a spread construction.
- **Look-Ahead Bias**: Contamination of a backtest or signal by parameters estimated using future data not available at trade time.
- **Ornstein-Uhlenbeck Half-Life**: Expected number of trading days (`-ln(2)/lambda`) for a stationary spread to revert halfway back toward its mean.
- **Regime Break**: A permanent fundamental, regulatory, or corporate shift that snaps a historical statistical spread relationship.
- **Time-Stop**: A pre-committed maximum holding duration (e.g., `2–3×` half-life) after which a non-reverting pair is exited flat.
- **Volatility-Matching**: Sizing pair legs inversely to standalone volatility (`N_A·σ_A = N_B·σ_B`) so neither leg dominates P&L swings.
- **Z-Score (`z_t`)**: Standardized distance of the current spread from its trailing mean, measured in trailing standard deviations (`(S_t - μ_S) / σ_S`).

---

**Next:** [6.5 — Institutional Portfolio Construction, Vol Sizing, Journaling & Attribution](05-portfolio-construction-attribution.md)
