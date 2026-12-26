# 6.5 — Institutional Portfolio Construction, Vol Sizing, Journaling & Attribution

> **Part VI:** Institutional Trading Process & Long-Short Execution (ITPM Core)
> **Focus:** Volatility-adjusted sizing, hidden factor crowding, drawdown de-risking ladders, stop/trailing discipline, and institutional performance attribution
> **PLO:** Assemble a risk-balanced multi-position long-short portfolio with automated drawdown scaling and audit true Long Alpha, Short Alpha, Net Beta, and Carry attribution
> **Prerequisites:** [6.4 — Pairs Trading, Sector Relative Value & Cointegrated Spreads](04-pairs-relative-value.md), [5.5 — Quantitative Risk & Portfolio Math: Markowitz, VaR/CVaR, Kelly & Risk Parity](../p5-quant/05-quant-risk-portfolio-math.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. **Size every position by Volatility / ATR Risk Budget** (`Weight_i ∝ TargetVol / sigma_i` or `Shares = RiskBudget / (k × ATR)`) instead of broken equal-rupee weighting.
2. **Detect hidden factor crowding** using pairwise correlations and Effective Independent Bets (`N_eff`) so six correlated bank/NBFC stocks never masquerade as "diversification."
3. **Implement a mechanical Drawdown Protocol & Exposure Scaling Ladder** that trims gross exposure automatically during drawdowns to prevent geometric ruin.
4. **Distinguish fundamental invalidation stops, volatility-calibrated stops, and trailing profit locks** to protect positive skew without getting shaken out by daily noise.
5. **Run an Institutional Trade Journal & Return Attribution Engine** decomposing total P&L into **Long Alpha**, **Short Alpha**, **Net Beta**, and **Costs/Carry**, plus behavioral error tags.

---

## 1. Volatility-Adjusted Position Sizing (Why Equal-Rupee Fails)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Suppose you put `₹10 lakhs` into a calm power utility (which moves `±1%` a day) and `₹10 lakhs` into a wild small-cap defense stock (which moves `±3%` a day). On paper, your spreadsheet proudly says *"50% Utility / 50% Small-Cap — nicely balanced!"*

In reality, the small-cap swings **three times harder** (`9×` more variance!). Whether your portfolio has a great month or a terrible month depends almost entirely on that one wild small-cap; the utility is basically furniture. Institutional portfolio managers never allocate equal *rupees* — they allocate **equal risk budgets**. Volatile stocks automatically get smaller rupee weights; calm stocks earn larger rupee weights so *every idea has an equal voice in P&L*.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Two equivalent institutional formulations:

```text
Method A — ATR Stop-Budget Sizing (Single-Trade Precision):
    Shares_i = floor( Risk_Budget / (k × ATR_i) )      (typically k = 2.0 to 2.5)

Method B — Inverse-Volatility Weighting (Portfolio-Level Risk Parity):
    raw_i    = 1 / sigma_i
    w_i      = raw_i / sum(raw_j)
    Notice:  w_i × sigma_i = constant across all positions!
```

Compare two stocks both trading at `₹400` inside a `₹1,00,00,000` (₹1 Cr) book with `1.00%` (`₹1,00,000`) risk budget per idea and `2 × ATR` stop:
- **Calm Utility U (`ATR_20 = ₹8`):** Stop = `₹16` -> `6,250` shares -> Notional = `₹25,00,000` (`25.0%` equity).
- **Wild Small-Cap S (`ATR_20 = ₹24`):** Stop = `₹48` -> `2,083` shares -> Notional = `₹8,33,200` (`8.33%` equity).

Now check 3-asset inverse-vol weights for annualized vols `15%`, `30%`, `45%`:

```python
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP

def atr_position_size(
    equity: Decimal,
    risk_pct: Decimal,
    price: Decimal,
    atr: Decimal,
    k_atr: Decimal = Decimal("2"),
) -> tuple[int, Decimal, Decimal]:
    risk_budget = equity * risk_pct
    stop_dist = k_atr * atr
    shares = int((risk_budget / stop_dist).to_integral_value(rounding=ROUND_DOWN))
    notional = Decimal(shares) * price
    weight_pct = ((notional / equity) * Decimal("100")).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return shares, notional, weight_pct

def inverse_vol_weights(vols: dict[str, Decimal]) -> dict[str, Decimal]:
    inv = {sym: Decimal("1") / v for sym, v in vols.items()}
    total_inv = sum(inv.values(), Decimal("0"))
    return {
        sym: ((val / total_inv) * Decimal("100")).quantize(Decimal("0.01"), ROUND_HALF_UP)
        for sym, val in inv.items()
    }

eq = Decimal("10000000")
print("Utility U (ATR ₹8)   :", atr_position_size(eq, Decimal("0.01"), Decimal("400"), Decimal("8")))
print("SmallCap S (ATR ₹24) :", atr_position_size(eq, Decimal("0.01"), Decimal("400"), Decimal("24")))

vols = {"UTILITY": Decimal("0.15"), "BANK": Decimal("0.30"), "SMALLCAP": Decimal("0.45")}
weights = inverse_vol_weights(vols)
for sym, w in weights.items():
    contrib = (w * vols[sym]).quantize(Decimal("0.01"), ROUND_HALF_UP)
    print(f"Inv-Vol {sym:<9} | Weight: {w:>5}% | Standalone Vol Contrib: {contrib}%")
```

Output:
```text
Utility U (ATR ₹8)   : (6250, Decimal('2500000'), Decimal('25.00'))
SmallCap S (ATR ₹24) : (2083, Decimal('833200'), Decimal('8.33'))
Inv-Vol UTILITY   | Weight: 54.55% | Standalone Vol Contrib: 8.18%
Inv-Vol BANK      | Weight: 27.27% | Standalone Vol Contrib: 8.18%
Inv-Vol SMALLCAP  | Weight: 18.18% | Standalone Vol Contrib: 8.18%
```

Every asset contributes an exact `8.18%` standalone volatility slice — no single volatile stock can hijack the portfolio!

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Low-Vol Concentration Trap:** Pure `1 / sigma` sizing can allocate `25–35%` of equity into a sleepy stock whose volatility was artificially suppressed before a sudden regulatory shock (e.g., a low-vol telecom or utility hit by a surprise tariff/court order). Always pair volatility sizing with a **hard max single-name weight cap** (e.g., `10%` Long cap, `6%` Short cap).
- **Stale Volatility:** A stock trading at `15%` realized vol can jump to `45%` vol overnight after an earnings shock. Re-measure ATR/vol weekly and rebalance positions that exceed `1.5×` their target risk budget.

---

## 2. Portfolio Correlation & Hidden Factor Crowding

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a trader proudly showing off his "diversified 6-stock portfolio": HDFC Bank, ICICI Bank, Bajaj Finance, Shriram Finance, LIC Housing Finance, and SBI. He thinks he has six separate lifeboats. Then the RBI tightens liquidity and hikes credit risk weights — and **all six boats sink at the exact same second!**

He did not own six diversified bets; he owned **one giant leveraged Indian credit-cycle bet wearing six different logos**. Diversification is NOT counting tickers — it is counting **uncorrelated return drivers**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For `N` equal-volatility positions (`sigma` each) with average pairwise correlation `rho`:

```text
Portfolio Volatility :  sigma_p = sigma × sqrt( (1 + (N - 1) × rho) / N )
Effective Independent Bets:
                        N_eff   = N / (1 + (N - 1) × rho)
```

Compare `N = 6` positions (`sigma = 24%` each) when truly uncorrelated (`rho = 0.00`) vs. crowded in one sector (`rho = 0.80`):

```python
from decimal import Decimal, ROUND_HALF_UP

def crowding_audit(n: int, sigma_pct: Decimal, avg_rho: Decimal) -> tuple[Decimal, Decimal]:
    n_d = Decimal(n)
    denom = Decimal("1") + (n_d - Decimal("1")) * avg_rho
    port_vol = sigma_pct * (denom / n_d).sqrt()
    n_eff = n_d / denom
    q2 = Decimal("0.01")
    return port_vol.quantize(q2, ROUND_HALF_UP), n_eff.quantize(q2, ROUND_HALF_UP)

for label, rho in [
    ("6 Independent Themes (rho=0.00)", Decimal("0.00")),
    ("6 Moderate-Corr Ideas (rho=0.25)", Decimal("0.25")),
    ("6 Crowded Financials (rho=0.80)", Decimal("0.80")),
]:
    pv, neff = crowding_audit(6, Decimal("24"), rho)
    print(f"{label:<34} | Port Vol: {pv:>5}% | Effective Bets (N_eff): {neff}")
```

Output:
```text
6 Independent Themes (rho=0.00)    | Port Vol:  9.80% | Effective Bets (N_eff): 6.00
6 Moderate-Corr Ideas (rho=0.25)   | Port Vol: 14.70% | Effective Bets (N_eff): 2.67
6 Crowded Financials (rho=0.80)    | Port Vol: 21.91% | Effective Bets (N_eff): 1.20
```

At `rho = 0.80`, your six tickers collapse into **`1.20` effective bets** and your portfolio volatility stays stuck at `21.91%` instead of dropping to `9.80%`!

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Hidden Cross-Sector Factor Crowding:** Even owning 1 Bank, 1 Real Estate developer, 1 Auto lender, and 1 Capital Goods stock looks like "four different sectors," yet all four load heavily on the exact same **Indian Domestic Interest-Rate & Capex factor**. Cap gross exposure per macro theme/sector (e.g., `<= 25%` gross per sector, `<= 15%` net per sector).
- **Diversification Across Long *and* Short Themes:** Pair uncorrelated themes (e.g., India Financials RV + US-export IT RV + Metals Macro Short + Pharma Long) to lift `N_eff` above `6–8` genuine independent drivers.

---

## 3. Dynamic Exposure Scaling & Drawdown Protocol

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

When a Formula 1 driver hits sudden heavy rain on the track, does he stomp the accelerator to "make back the lap time he just lost"? No — that puts him straight into the concrete wall! He immediately shifts into wet-weather mode, trims speed until he feels grip return, and survives to win the race once the track dries.

Retail traders do the exact opposite in a drawdown: they **increase** size to "get back to breakeven faster" (martingale tilt). Institutional desks enforce a pre-written, non-negotiable **Drawdown Scaling Ladder**: the deeper the drawdown from peak equity, the smaller your gross exposure and `1R` risk budget automatically become. You earn the right to run full gross exposure *only* when your process is in sync with the current market regime.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

First, remember the brutal **geometric asymmetry of drawdowns**:

```text
Required_Recovery_Pct = Drawdown / (1 - Drawdown)
  -5%  DD ->  +5.26% needed
  -10% DD -> +11.11% needed
  -25% DD -> +33.33% needed
  -50% DD -> +100.00% needed (career-ending!)
```

Second, codify an institutional **Drawdown Exposure Ladder** (starting peak equity `₹1,00,00,000`, base gross limit `140%`):
- **Tier 0 (`0%` to `-4.99%` DD):** `100%` of base gross (`140%`), normal `1.0%` risk per trade.
- **Tier 1 (`-5.00%` to `-9.99%` DD):** Cut gross by `25%` (`105%`), cut per-trade risk to `0.75%`.
- **Tier 2 (`-10.00%` to `-14.99%` DD):** Cut gross by `50%` (`70%`), cut per-trade risk to `0.50%`.
- **Tier 3 (`>= -15.00%` DD):** Risk-Off Freeze (`<= 35%` gross, zero new risk until full attribution audit).

```python
from decimal import Decimal, ROUND_HALF_UP

def drawdown_risk_ladder(
    peak_equity: Decimal,
    current_equity: Decimal,
    base_gross_limit: Decimal = Decimal("1.40"),
) -> dict[str, Decimal | str]:
    dd = (peak_equity - current_equity) / peak_equity
    if dd < Decimal("0.05"):
        tier, scale, risk_pct = "TIER_0_NORMAL", Decimal("1.00"), Decimal("0.0100")
    elif dd < Decimal("0.10"):
        tier, scale, risk_pct = "TIER_1_TRIM_25", Decimal("0.75"), Decimal("0.0075")
    elif dd < Decimal("0.15"):
        tier, scale, risk_pct = "TIER_2_TRIM_50", Decimal("0.50"), Decimal("0.0050")
    else:
        tier, scale, risk_pct = "TIER_3_FREEZE", Decimal("0.25"), Decimal("0.0025")

    allowed_gross_pct = base_gross_limit * scale
    max_gross_inr = (current_equity * allowed_gross_pct).quantize(Decimal("0.01"), ROUND_HALF_UP)
    recovery_needed = ((dd / (Decimal("1") - dd)) * Decimal("100")).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return {
        "tier": tier,
        "dd_pct": (dd * Decimal("100")).quantize(Decimal("0.01"), ROUND_HALF_UP),
        "recovery_needed_pct": recovery_needed,
        "allowed_gross_pct": (allowed_gross_pct * Decimal("100")).quantize(Decimal("0.01"), ROUND_HALF_UP),
        "max_gross_inr": max_gross_inr,
        "per_trade_risk_pct": (risk_pct * Decimal("100")).quantize(Decimal("0.01"), ROUND_HALF_UP),
    }

for eq in [Decimal("10000000"), Decimal("9500000"), Decimal("9000000"), Decimal("8400000")]:
    r = drawdown_risk_ladder(Decimal("10000000"), eq)
    print(f"Eq ₹{eq:>10,.0f} | DD -{r['dd_pct']:>5}% (Need +{r['recovery_needed_pct']:>5}%) | {r['tier']:<14} | Max Gross: {r['allowed_gross_pct']:>6}% (₹{r['max_gross_inr']:>11,.2f})")
```

Output:
```text
Eq ₹10,000,000 | DD - 0.00% (Need + 0.00%) | TIER_0_NORMAL  | Max Gross: 140.00% (₹14,000,000.00)
Eq ₹ 9,500,000 | DD - 5.00% (Need + 5.26%) | TIER_1_TRIM_25 | Max Gross: 105.00% (₹ 9,975,000.00)
Eq ₹ 9,000,000 | DD -10.00% (Need +11.11%) | TIER_2_TRIM_50 | Max Gross:  70.00% (₹ 6,300,000.00)
Eq ₹ 8,400,000 | DD -16.00% (Need +19.05%) | TIER_3_FREEZE  | Max Gross:  35.00% (₹ 2,940,000.00)
```

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Stop-Loss & Profit-Taking Discipline:** Never widen a stop-loss once a trade is live (that violates `1R` budgeting). Use **two coordinated exit gates**:
  1. **Fundamental Invalidation Stop:** Exit immediately if your thesis breaks (margin miss, unexpected promoter pledge, macro Quad flip) even if price has not yet hit your technical stop.
  2. **Volatility-Calibrated / Trailing Stop:** Place initial stops outside normal noise (`2.0–2.5 × ATR`); once a winner crosses `+2R`, trim 1/3 to lock profit and trail the remainder behind a structural swing low or `2.5 × ATR` chandelier so winners reach `+4R` to `+6R`!
- **Cutting Too Early After Recovery:** Scale gross *back up* symmetrically only as equity climbs back across tier thresholds — never jump from Tier 2 straight back to `140%` gross after one lucky day.

---

## 4. Institutional Trade Journal & Performance Attribution

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a cricket batter who scores `68` runs in a match. Was that a brilliant innings? Maybe — unless `45` of those runs were lucky top-edged boundaries off full tosses while he missed every genuine delivery! Unless you review the ball-by-ball video, you will repeat bad habits and get bowled for `0` next week.

In portfolio management, total return (`+6.85%`) is a blunt headline number that hides *where* the money actually came from. **Performance Attribution** splits every rupee of return into four crystal-clear buckets:
1. **Long-Book Alpha:** Did your long picks actually beat their beta-adjusted benchmark?
2. **Short-Book Alpha:** Did your shorts actually lag their beta-adjusted benchmark (even in a bull market!)?
3. **Net Beta Contribution:** How much was simply riding the Nifty wave up or down?
4. **Costs & Carry:** How much leaked to commissions, slippage, STT, SLBM fees, and futures rollover?

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For benchmark return `R_m`, Long book `(w_L, beta_L, R_L)`, Short book `(w_S, beta_S, R_S_stock)`, and total friction/carry drag `C`:

```text
Long_Beta_Contrib   =  w_L × beta_L × R_m
Long_Alpha_Contrib  =  w_L × (R_L - beta_L × R_m)

Short_Beta_Contrib  = -w_S × beta_S × R_m
Short_Alpha_Contrib = -w_S × (R_S_stock - beta_S × R_m)

Net_Beta_Contrib    = Long_Beta_Contrib + Short_Beta_Contrib
Net_Portfolio_Ret   = Long_Alpha_Contrib + Short_Alpha_Contrib + Net_Beta_Contrib - C
```

Worked Quarterly Audit (`Nifty R_m = +6.00%`, `Costs/Carry = 0.65%`):
- Long Book: `w_L = 0.90`, `beta_L = 1.10`, realized return `R_L = +10.00%`
- Short Book: `w_S = 0.60`, `beta_S = 0.95`, shorted stocks rose `R_S = +2.50%` (so short book lost `-1.50%` raw — yet wait until you see its *alpha*!)

```python
from decimal import Decimal, ROUND_HALF_UP

def attribute_quarter(
    r_m: Decimal,
    w_l: Decimal, beta_l: Decimal, r_l: Decimal,
    w_s: Decimal, beta_s: Decimal, r_s_stock: Decimal,
    costs_carry: Decimal,
) -> dict[str, Decimal]:
    long_beta = w_l * beta_l * r_m
    long_alpha = w_l * (r_l - beta_l * r_m)
    short_beta = -w_s * beta_s * r_m
    short_alpha = -w_s * (r_s_stock - beta_s * r_m)
    net_beta = long_beta + short_beta
    gross_ret = long_alpha + short_alpha + net_beta
    net_ret = gross_ret - costs_carry

    q2 = Decimal("0.01")
    return {
        "Long Alpha": (long_alpha * Decimal("100")).quantize(q2, ROUND_HALF_UP),
        "Short Alpha": (short_alpha * Decimal("100")).quantize(q2, ROUND_HALF_UP),
        "Net Beta": (net_beta * Decimal("100")).quantize(q2, ROUND_HALF_UP),
        "Costs & Carry": (-costs_carry * Decimal("100")).quantize(q2, ROUND_HALF_UP),
        "Net Total Return": (net_ret * Decimal("100")).quantize(q2, ROUND_HALF_UP),
    }

attrib = attribute_quarter(
    r_m=Decimal("0.0600"),
    w_l=Decimal("0.90"), beta_l=Decimal("1.10"), r_l=Decimal("0.1000"),
    w_s=Decimal("0.60"), beta_s=Decimal("0.95"), r_s_stock=Decimal("0.0250"),
    costs_carry=Decimal("0.0065"),
)
for k, v in attrib.items():
    print(f"{k:<18}: {v:>+6.2f}%")
```

Output:
```text
Long Alpha        :  +3.06%
Short Alpha       :  +1.92%
Net Beta          :  +2.52%
Costs & Carry     :  -0.65%
Net Total Return  :  +6.85%
```

Look at that institutional insight: an amateur would see the short stocks rise `+2.50%` and panic (*"My short book lost money! I suck at shorting!"*). Attribution reveals the truth: with `beta_S = 0.95` in a `+6.00%` rally, those stocks *should* have risen `+5.70%` — rising only `+2.50%` generated **`+1.92%` of genuine Short Alpha**, bringing total pure alpha to **`+4.98%`** in a single quarter!

### Step 3: Break the Model (Journal Discipline & Behavioral Error Tags)

Every closed trade in an institutional journal logs **both quantitative metrics and behavioral tags**:
- **Metrics:** Hit Rate, Slugging Ratio, Realized `R`, Sharpe, Sortino, Max Drawdown, Holding Days, Catalyst Outcome.
- **Behavioral Error Tags:** `NO_CATALYST`, `OVERSIZED`, `WIDENED_STOP`, `EARLY_PROFIT_CUT`, `REVENGE_ENTRY`, `CROWDED_FACTOR`, `CLEAN_PROCESS`.
- **The 90-Day Mirror:** If `70%` of your losses carry the tags `WIDENED_STOP` or `NO_CATALYST`, you do not need a fancier ML model — you simply need to stop violating your own rules!

---

## Step 4: The Feynman Blank-Page Checkpoint

Close the text and teach back these four institutional portfolio disciplines:

1. **Equal Risk vs. Equal Rupees:** Why does an equal-rupee allocation between a `15%`-vol utility and a `45%`-vol small-cap secretly turn your portfolio into a small-cap gamble?
2. **The Six-Bank Illusion:** Explain how six `24%`-vol financial stocks at `rho = 0.80` collapse into only `1.20` effective bets.
3. **Wet-Weather Driving:** Sketch the 4-tier Drawdown Scaling Ladder and explain why geometric recovery math (`-50%` needs `+100%`) makes cutting gross during drawdowns mandatory.
4. **Short Alpha in a Bull Market:** Explain how a short book whose underlying stocks rose `+2.5%` during a `+6.0%` Nifty rally actually generated **positive Short Alpha**.

### Institutional Portfolio Construction & Feedback Loop

```text
  [Approved Ideas (Ch 6.2-6.4)]
               |
               v
  [Vol/ATR Sizing Engine] -----> Cap Single-Name Weight (Long<=10%, Short<=6%)
               |
               v
  [Correlation & Factor Gate] -> Check N_eff, Sector Caps, Net Beta Target
               |
               v
  [Drawdown Scaling Ladder] ---> Tier 0 (100%) / Tier 1 (75%) / Tier 2 (50%) / Freeze
               |
               v
  [Live Execution & Stops] ----> Fundamental Invalidation + 2×ATR / Trailing Lock
               |
               v
  [Quarterly Attribution] -----> Long α | Short α | Net β | Costs | Behavioral Tags
               |                                                        |
               +--------------< Process Refinement Loop <---------------+
```

---

## Tantra Verification Lab

### Lab Goal
Build an end-to-end `decimal.Decimal` Portfolio Risk & Attribution Auditor combining Tantra's ATR indicator (`tantra.indicators.Atr`) and synthetic OHLCV bars (`tantra_examples.synthetic_bars`) with drawdown scaling and quarterly attribution, and inspect `tantra-examples/examples/strategies/16_dynamic_position_sizing.py` and `tantra-examples/examples/stocksharp/05_risk_parity.py`.

### Lab Code
```python
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from tantra.indicators import Atr
from tantra_examples.synthetic_bars import generate_bars

# 1. Measure ATR on two synthetic assets with different volatility regimes
calm_bars = generate_bars(symbol="NSE:POWERGRID", count=40, start_price=Decimal("300"), volatility=Decimal("0.012"))
wild_bars = generate_bars(symbol="NSE:MIDCAPDEF", count=40, start_price=Decimal("300"), volatility=Decimal("0.036"))

def latest_atr(bars) -> tuple[Decimal, Decimal]:
    atr = Atr(period=14)
    val = Decimal("0")
    for bar in bars:
        res = atr.update(bar.high, bar.low, bar.close)
        if res is not None:
            val = Decimal(str(res))
    return Decimal(str(bars[-1].close)), val

p_calm, atr_calm = latest_atr(calm_bars)
p_wild, atr_wild = latest_atr(wild_bars)

# 2. Apply Drawdown Ladder + 2×ATR Volatility Sizing
peak_eq = Decimal("10000000")
curr_eq = Decimal("9400000")  # -6.0% drawdown -> Tier 1 (trim 25%, risk 0.75%)
dd = (peak_eq - curr_eq) / peak_eq
risk_pct = Decimal("0.0075") if dd >= Decimal("0.05") else Decimal("0.0100")
risk_budget = curr_eq * risk_pct  # ₹70,500 per idea

def size_trade(price: Decimal, atr_val: Decimal) -> tuple[int, Decimal]:
    stop_dist = Decimal("2") * atr_val
    shares = int((risk_budget / stop_dist).to_integral_value(rounding=ROUND_DOWN))
    return shares, (Decimal(shares) * price).quantize(Decimal("0.01"), ROUND_HALF_UP)

sh_calm, not_calm = size_trade(p_calm, atr_calm)
sh_wild, not_wild = size_trade(p_wild, atr_wild)

print(f"Drawdown: -{dd*100:.2f}% -> Active Risk Budget (1R): ₹{risk_budget:,.2f}")
print(f"Calm Utility | Close: ₹{p_calm:.2f} | ATR: ₹{atr_calm:.2f} | Shares: {sh_calm} | Notional: ₹{not_calm:,.2f}")
print(f"Wild MidCap  | Close: ₹{p_wild:.2f} | ATR: ₹{atr_wild:.2f} | Shares: {sh_wild} | Notional: ₹{not_wild:,.2f}")
```

### Expected Output
*(Exact close/ATR figures depend on the synthetic bar seed, while the risk-parity ratio holds deterministically:)*
```text
Drawdown: -6.00% -> Active Risk Budget (1R): ₹70,500.00
Calm Utility | Close: ₹... | ATR: ₹~4-6   | Shares: ~3× larger | Notional: ~3× larger
Wild MidCap  | Close: ₹... | ATR: ₹~12-18 | Shares: ~1×        | Notional: ~1×
```

Verify that `sh_calm * (2 * atr_calm) ≈ ₹70,500` and `sh_wild * (2 * atr_wild) ≈ ₹70,500` — both positions risk the exact same `₹70,500` (`0.75%` Tier-1 equity budget) on a `2 × ATR` move!

### Perturbation Challenge
1. Impose a hard single-name notional cap of `12.0%` of current equity (`₹11,28,000`). Confirm whether `Calm Utility` hits the notional cap before its `2 × ATR` budget and cap `sh_calm` accordingly.
2. Add a `journal_audit()` function over 10 closed trades that groups total P&L by Behavioral Error Tag (`CLEAN_PROCESS`, `WIDENED_STOP`, `NO_CATALYST`) and prints the percentage of losses caused by discipline violations.

### Hand-in Checklist
- [ ] All ATR sizing, drawdown tiering, and attribution calculations use `decimal.Decimal` (zero floats).
- [ ] Verified equal `1R` rupee risk across calm vs. wild volatility regimes and enforced single-name caps.
- [ ] Reviewed `tantra-examples/examples/strategies/16_dynamic_position_sizing.py` and `tantra-examples/examples/stocksharp/05_risk_parity.py`.

---

## Practice Problems

1. **ATR Risk Sizing:** Portfolio equity is `₹50,00,000`, risk per trade is `1.0%`, and stop multiplier is `2.5 × ATR`. Stock A (`₹800`, `ATR = ₹16`) and Stock B (`₹800`, `ATR = ₹40`) are both approved longs. Compute shares, notional value, and equity weight for each.
2. **Inverse-Vol Weights:** Three stocks have annualized vols of `20%`, `30%`, and `60%`. Compute exact inverse-volatility weights summing to `100%` and verify their standalone volatility contributions are identical.
3. **Factor Crowding (`N_eff`):** A trader holds `8` IT & US-export stocks (`sigma = 25%` each) with average pairwise correlation `rho = 0.70`. Compute portfolio annualized volatility and Effective Independent Bets (`N_eff`). How much lower would volatility be if `rho = 0.10`?
4. **Drawdown Recovery Math:** A fund suffers a `-35.00%` drawdown after ignoring its de-risking protocol. What percentage gain is required solely to return to its previous high-water mark?
5. **Full Performance Attribution:** Over a quarter when Nifty falls `-8.00%`, a fund runs `w_L = 0.80` (`beta_L = 1.05`, realized `R_L = -5.00%`), `w_S = 0.70` (`beta_S = 1.10`, shorted stocks fell `R_S = -14.00%`), and pays `0.50%` in costs/carry. Decompose total net return into **Long Alpha**, **Short Alpha**, **Net Beta**, and **Costs/Carry**.

### Solutions

1. `Risk Budget = 50,00,000 × 0.01 = ₹50,000`.
   - Stock A: Stop = `2.5 × 16 = ₹40` -> `Shares = 50,000 / 40 = 1,250` -> Notional = `₹10,00,000` (`20.00%` equity).
   - Stock B: Stop = `2.5 × 40 = ₹100` -> `Shares = 50,000 / 100 = 500` -> Notional = `₹4,00,000` (`8.00%` equity).
2. Inverse vols: `1/0.20 = 5.0`, `1/0.30 = 3.333333`, `1/0.60 = 1.666667`. Sum = `10.00`.
   - Exact weights: `w_1 = 50.00%`, `w_2 = 33.33%`, `w_3 = 16.67%`.
   - Standalone vol contributions: `50% × 20% = 10.00%`, `33.33% × 30% = 10.00%`, `16.67% × 60% = 10.00%`.
3. - At `rho = 0.70`: `denom = 1 + 7 × 0.70 = 5.90`. `N_eff = 8 / 5.90 = 1.36` bets! `sigma_p = 25% × sqrt(5.90 / 8) = 25% × 0.8588 = 21.47%`.
   - At `rho = 0.10`: `denom = 1 + 7 × 0.10 = 1.70`. `N_eff = 8 / 1.70 = 4.71` bets. `sigma_p = 25% × sqrt(1.70 / 8) = 25% × 0.4610 = 11.52%` (nearly half the volatility!).
4. `Required Recovery = 0.35 / (1 - 0.35) = 0.35 / 0.65 = +53.85%`.
5. - `Long Beta = 0.80 × 1.05 × (-8.00%) = -6.72%`.
   - `Long Alpha = 0.80 × (-5.00% - (-8.40%)) = 0.80 × (+3.40%) = +2.72%` (Check: `-6.72% + 2.72% = -4.00% = 0.80 × -5%`).
   - `Short Beta = -0.70 × 1.10 × (-8.00%) = +6.16%`.
   - `Short Alpha = -0.70 × (-14.00% - (-8.80%)) = -0.70 × (-5.20%) = +3.64%` (Check: `+6.16% + 3.64% = +9.80% = 0.70 × 14%`).
   - `Net Beta = -6.72% + 6.16% = -0.56%`.
   - `Costs/Carry = -0.50%`.
   - **Net Total Return** = `+2.72% + 3.64% - 0.56% - 0.50% = +5.30%`!

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. Why is equal-rupee position sizing flawed in a multi-stock portfolio? | It violates exchange rules | High-volatility stocks dominate portfolio variance while calm stocks barely matter | It creates zero beta | It forces daily rebalancing | B |
| 2. Under inverse-volatility weighting (`w_i ∝ 1/sigma_i`), what is equalized across all holdings? | Rupee notional | Share count | Standalone volatility contribution (`w_i · sigma_i`) | Dividend yield | C |
| 3. Six `24%`-vol financial stocks with `rho = 0.80` represent roughly how many Effective Independent Bets (`N_eff`)? | 6.00 | 4.80 | 3.00 | 1.20 | D |
| 4. What should an institutional desk do automatically when a portfolio hits a `-10%` drawdown from peak equity? | Double leverage to recover fast | Remove stop-losses | Cut gross exposure (e.g., by 50%) and reduce per-trade risk budget | Switch to 5-minute scalping | C |
| 5. How much return is needed to recover from a `-50%` drawdown? | `+50%` | `+75%` | `+100%` | `+150%` | C |
| 6. During a `+6%` index rally, your `beta = 1.0` short book rises `+2%`. What is your Short Alpha? | `-2%` | `-6%` | `+4%` per unit short notional | `0%` | C |
| 7. Which journal metric directly exposes whether losses stem from bad discipline rather than bad research? | Ticker alphabetization | Behavioral Error Tags (`WIDENED_STOP`, `NO_CATALYST`, etc.) | Broker login count | Daily index close | B |

---

## Glossary

- **ATR Risk-Budget Sizing**: Computing share count as `floor(RiskBudget / (k × ATR))` so every trade risks the same rupee amount on a volatility-calibrated stop.
- **Behavioral Error Tag**: A standardized label in a trade journal (`WIDENED_STOP`, `OVERSIZED`, `NO_CATALYST`) that quantifies discipline leakage separately from idea quality.
- **Drawdown Scaling Ladder**: A pre-committed rule set that mechanically reduces gross exposure and per-trade risk as drawdown deepens from high-water mark.
- **Effective Independent Bets (`N_eff`)**: `N / (1 + (N - 1)·rho)`; measures true diversification after adjusting for pairwise correlation.
- **Factor Crowding**: Unintentionally stacking multiple positions that all respond to the same underlying macro or sector factor (e.g., RBI rates or crude oil).
- **Fundamental Invalidation Stop**: Exiting a position immediately when its underlying earnings, balance-sheet, or macro thesis breaks — regardless of price stop distance.
- **High-Water Mark (HWM)**: The highest historical portfolio equity value achieved, from which current drawdown is measured.
- **Inverse-Volatility Weighting**: Sizing holdings proportionally to `1 / sigma_i` so each position contributes equal standalone volatility.
- **Performance Attribution**: Mathematical decomposition of net portfolio return into Long Alpha, Short Alpha, Net Beta, and Costs/Carry.
- **Sortino Ratio**: Risk-adjusted return metric dividing excess return by *downside* volatility only, penalizing harmful losses rather than upside skew.

---

**Next:** [7.1 — Forwards & Futures: Cost of Carry, Basis, Margin, Rollover & FX](../p7-derivatives-governance/01-forwards-futures.md)
