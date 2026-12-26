# 6.3 — Long-Short Book Architecture: Gross/Net Exposure, Alpha vs. Beta & Shorting

> **Part VI:** Institutional Trading Process & Long-Short Execution (ITPM Core)
> **Focus:** Alpha/beta separation, gross & net exposure math, dollar-neutral vs. beta-neutral traps, short-selling mechanics, and Indian SEBI/F&O/SLBM realities
> **PLO:** Architect and audit a long-short equity book with precise gross, net, and beta exposure while managing short-squeeze, borrow, and Indian rollover hazards
> **Prerequisites:** [6.2 — Top-Down Macro-to-Micro Idea Generation, Catalysts & Variant Perception](02-macro-to-micro-idea-generation.md), [3.3 — Time Value of Money, NPV/IRR, Cost of Capital (WACC) & CAPM](../p3-fundamentals/03-tvm-wacc-capm.md)

---

## Learning Objectives

By the end of this chapter, you will be able to:

1. **Separate security-selection Alpha from market Beta** mathematically and show how a short book turns a `-20%` bear market into a positive-return quarter.
2. **Compute and manage Gross Exposure, Net Exposure, and Net Portfolio Beta** across market-neutral, 130/30, and macro-dynamic long-short books.
3. **Expose the "Fake Dollar-Neutral" trap** where equal rupee longs and shorts still carry massive hidden market beta, and solve for exact beta-neutral leg weights.
4. **Quantify short-selling mechanics and hazards** — locate/borrow fees, recall risk, asymmetric uncapped loss, and short-squeeze convexity.
5. **Navigate Indian shorting realities** under SEBI rules: intraday MIS vs. overnight Single-Stock Futures, Index Futures, Options, NSE SLBM, and rollover basis risk.

---

## 1. Separating Alpha from Beta

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine you are a brilliant swimmer racing in a river. You swim forward at `4 km/h` (your skill = **Alpha**). On a sunny day, the river current flows downstream at `+10 km/h` (the bull market = **Beta**), so you look like an Olympic superhero zooming at `+14 km/h`.

Then monsoon floods reverse the river current to `-20 km/h` (a bear market). Even though you are still swimming brilliantly at `+4 km/h`, you get swept backwards at `-16 km/h`! That is the curse of **long-only investing**: even with genuine stock-picking alpha, a bear market still hands you a brutal 30–50% drawdown.

A **long-short book** puts a second boat facing *upstream* (shorting weak businesses that sink faster than the current). The river current pushes your long boat backward by `-20%` and pushes your short boat *forward* by `+20%` — the current cancels out! All that remains is the sum of your long skill (`+4%`) plus your short skill (`+6%`).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Model each book's return using a single-factor market decomposition:

```text
Long Book Return   :  R_L = alpha_L + beta_L × R_m
Short Stock Return :  R_S = alpha_S_stock + beta_S × R_m
Short Book P&L     : -R_S = (-alpha_S_stock) - beta_S × R_m
                          = alpha_short - beta_S × R_m

Portfolio Return (weights w_L > 0, w_S > 0):
    R_p = w_L × R_L - w_S × R_S
        = (w_L × alpha_L + w_S × alpha_short) + (w_L × beta_L - w_S × beta_S) × R_m
          \_______________ ALPHA ____________/   \___________ NET BETA ___________/
```

Worked Bear-Market Proof (`R_m = -20.00%`):
- Long-only manager (`w_L = 1.00`, `beta_L = 1.00`, `alpha_L = +4.00%`): loses `-16.00%` despite beating the index by `+400 bps`.
- Balanced Long-Short manager (`w_L = 0.80`, `w_S = 0.80`, both `beta = 1.00`, `alpha_L = +4.00%`, `alpha_short = +6.00%`):

```python
from decimal import Decimal, ROUND_HALF_UP

def book_return(
    w_l: Decimal, beta_l: Decimal, alpha_l: Decimal,
    w_s: Decimal, beta_s: Decimal, alpha_short: Decimal,
    r_market: Decimal,
) -> tuple[Decimal, Decimal, Decimal]:
    alpha_pnl = w_l * alpha_l + w_s * alpha_short
    net_beta = w_l * beta_l - w_s * beta_s
    beta_pnl = net_beta * r_market
    total = alpha_pnl + beta_pnl
    return alpha_pnl, beta_pnl, total

r_m = Decimal("-0.20")
lo_a, lo_b, lo_tot = book_return(
    Decimal("1.00"), Decimal("1.00"), Decimal("0.04"),
    Decimal("0.00"), Decimal("0.00"), Decimal("0.00"),
    r_m,
)
ls_a, ls_b, ls_tot = book_return(
    Decimal("0.80"), Decimal("1.00"), Decimal("0.04"),
    Decimal("0.80"), Decimal("1.00"), Decimal("0.06"),
    r_m,
)

for label, a, b, t in [("Long-Only", lo_a, lo_b, lo_tot), ("Long-Short 80/80", ls_a, ls_b, ls_tot)]:
    print(f"{label:<18} | Alpha: {a*100:>+6.2f}% | Beta: {b*100:>+7.2f}% | Total: {t*100:>+7.2f}%")
```

Output:
```text
Long-Only          | Alpha:  +4.00% | Beta:  -20.00% | Total:  -16.00%
Long-Short 80/80   | Alpha:  +8.00% | Beta:   +0.00% | Total:   +8.00%
```

In a `-20%` crash, the long-short desk delivers **`+8.00%`** (`+3.20%` long alpha + `+4.80%` short alpha), outperforming the long-only manager by `+2,400 bps` with zero dependence on guessing the market bottom!

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Myth: "Shorting is only a hedge to protect my longs."**
  *Reality:* In ITPM and top hedge funds, shorts are an **independent alpha profit center**, not merely expensive insurance. If you short strong index ETFs just to "hedge," your short alpha is `0%` minus borrow/rollover fees. Shorting *deteriorating businesses* earns positive alpha *and* neutralizes beta simultaneously.
- **Edge Case: Correlation Spike During Liquidity Panics.**
  In a sudden crash, correlations jump toward `1.0`, which actually *helps* a balanced short book — provided you have not been forced to liquidate winners to meet margin calls on squeezed shorts.

---

## 2. Book Exposure Math: Gross, Net, Dollar-Neutral vs. Beta-Neutral

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Think of your portfolio as a twin-engine plane.
- **Gross Exposure** is how much total throttle you have pushed across *both* engines combined (`|Long| + |Short|`). Pushing `200%` gross means you are flying at double speed — every bump in the air hits you twice as hard!
- **Net Exposure** is which way the nose is pointing (`Long - Short`). Positive net means nose pointed up (bullish); negative net means nose pointed down (bearish); `0%` net means flying level.

Now here is the trap that destroys amateur hedge funds: suppose your left engine (Longs) is a `1.5×` turbo jet (high-beta cyclicals), and your right engine (Shorts) is a `0.75×` propeller (low-beta utilities). Even if both engines burn the exact same `₹1 Cr` of fuel (**Dollar-Neutral**), the turbo jet overpowers the propeller and pulls the plane sharply upward! To actually fly level (**Beta-Neutral**), you must match *thrust* (`Weight × Beta`), not fuel weight!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

For portfolio equity `E`, total long market value `L >= 0`, and total short market value `S >= 0`:

```text
Gross Exposure  = (L + S) / E           (Total risk footprint / leverage)
Net Exposure    = (L - S) / E           (Dollar directional tilt)
Net Beta        = (w_L × beta_L) - (w_S × beta_S)

Book Archetypes:
  1. Dollar-Neutral   : w_L = w_S           (Net Dollar = 0%, Net Beta != 0 if beta_L != beta_S!)
  2. Beta-Neutral     : w_L × beta_L = w_S × beta_S  (True zero market sensitivity)
  3. 130/30 Extension : w_L = 130%, w_S = 30% -> Gross = 160%, Net = +100%
  4. ITPM Macro Book  : Dynamic Net from +30% (Quad 1/2) to -20% (Quad 3/4)
```

Let's expose the Fake Dollar-Neutral trap and compute exact Beta-Neutral sizing at `150%` target gross (`beta_L = 1.50`, `beta_S = 0.75`):

```python
from decimal import Decimal, ROUND_HALF_UP

equity = Decimal("10000000")  # ₹1 Crore
beta_l = Decimal("1.50")      # High-beta cyclical longs
beta_s = Decimal("0.75")      # Defensive low-beta shorts

# 1. Fake Dollar-Neutral (100% Long / 100% Short)
w_l_fake, w_s_fake = Decimal("1.00"), Decimal("1.00")
net_dollar_fake = w_l_fake - w_s_fake
net_beta_fake = w_l_fake * beta_l - w_s_fake * beta_s
crash_pnl_fake = equity * net_beta_fake * Decimal("-0.10")  # -10% Nifty crash

# 2. True Beta-Neutral at 150% Gross:
#    w_L + w_S = G  and  w_L * beta_L = w_S * beta_S
#    => w_L = G * beta_S / (beta_L + beta_S),  w_S = G * beta_L / (beta_L + beta_S)
target_gross = Decimal("1.50")
w_l_bn = target_gross * beta_s / (beta_l + beta_s)
w_s_bn = target_gross * beta_l / (beta_l + beta_s)
net_dollar_bn = w_l_bn - w_s_bn
net_beta_bn = w_l_bn * beta_l - w_s_bn * beta_s
crash_pnl_bn = equity * net_beta_bn * Decimal("-0.10")

print(f"Fake Dollar-Neutral | Gross: 200% | Net INR: {net_dollar_fake*100:+.0f}% | Net Beta: {net_beta_fake:+.2f} | -10% Crash PnL: ₹{crash_pnl_fake:,.0f}")
print(f"True Beta-Neutral   | Gross: 150% | Net INR: {net_dollar_bn*100:+.0f}% | Net Beta: {net_beta_bn:+.2f} | -10% Crash PnL: ₹{crash_pnl_bn:,.0f}")
print(f"   -> Longs: ₹{equity * w_l_bn:,.0f} ({w_l_bn*100:.0f}%) | Shorts: ₹{equity * w_s_bn:,.0f} ({w_s_bn*100:.0f}%)")
```

Output:
```text
Fake Dollar-Neutral | Gross: 200% | Net INR: +0% | Net Beta: +0.75 | -10% Crash PnL: ₹-750,000
True Beta-Neutral   | Gross: 150% | Net INR: -50% | Net Beta: +0.00 | -10% Crash PnL: ₹0
   -> Longs: ₹5,000,000 (50%) | Shorts: ₹10,000,000 (100%)
```

Look how deceptive "0% Net Exposure" can be: the Fake Dollar-Neutral book still has `+0.75` hidden market beta and loses **`-₹7,50,000` (`-7.5%`)** in a `-10%` selloff! Meanwhile, the True Beta-Neutral book looks `-50%` net short in rupees, yet carries **exact `0.00` market beta**.

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Beta Instability (Trailing vs. Crisis Beta):** Historical 1-year beta is a backward-looking average. During a credit crisis, leveraged shorts can see their beta jump from `0.8` to `1.8`, while defensive longs drop to `0.4`. Recompute rolling 60-day and downside-only betas weekly.
- **Factor Neutrality Beyond Market Beta:** Even with `Net Beta = 0`, if all your longs are Small-Cap Value and all your shorts are Large-Cap Growth, you are running a massive hidden **Style Factor bet** (SMB/HML). Check sector and style exposures alongside market beta.

---

## 3. Short-Selling Mechanics & Asymmetric Hazards

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

When you buy a stock for `₹100`, the absolute worst thing that can happen is the company goes bankrupt to `₹0`. Your maximum loss is `-100%`, and as the stock falls, the position gets *smaller* inside your portfolio — it automatically shrinks its own risk.

When you **short** a stock at `₹100`, you borrow someone else's shares, sell them today, and promise to buy them back later. Now everything flips upside down:
1. Your maximum profit is capped at `+100%` (if it goes to `₹0`), while your loss is **theoretically infinite** (if it jumps to `₹300`, you lose `-200%`!).
2. Worse, **as a short moves against you, it grows LARGER in your portfolio!** A `4%` short that doubles suddenly becomes an `8%` monster eating your margin.
3. On top of that, you pay **borrow fees** every day, you owe any **dividends** declared while short, and the lender can **recall** the shares at the worst possible moment, forcing you to buy back into a vertical **short squeeze**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Short Total P&L = Shares × (Entry - Exit) - Borrow_Fee - Dividends_Paid - Friction
Borrow_Fee      = Short_Notional × Annual_Borrow_Rate × (Days_Held / 365)
Short_Return    = (Entry - Exit) / Entry      (capped at +100%; floor = -infinity!)
```

Let's quantify a hard-to-borrow short (12% annualized borrow fee over 60 days) and a `+120%` short squeeze on `1,000` shares shorted at `₹500` (`₹5,00,000` notional):

```python
from decimal import Decimal, ROUND_HALF_UP

shares = Decimal("1000")
entry = Decimal("500")
notional = shares * entry
borrow_rate = Decimal("0.12")
days = Decimal("60")

borrow_cost = (notional * borrow_rate * (days / Decimal("365"))).quantize(
    Decimal("0.01"), rounding=ROUND_HALF_UP
)
squeeze_price = Decimal("1100")  # +120% squeeze
squeeze_loss = shares * (entry - squeeze_price) - borrow_cost
loss_pct_of_notional = (squeeze_loss / notional) * Decimal("100")

print(f"Initial Short Notional : ₹{notional:,.2f}")
print(f"60-Day Borrow Cost     : ₹{borrow_cost:,.2f}")
print(f"Squeeze Exit @ ₹1,100  : ₹{squeeze_loss:,.2f} ({loss_pct_of_notional:.2f}% of notional!)")
```

Output:
```text
Initial Short Notional : ₹500,000.00
60-Day Borrow Cost     : ₹9,863.01
Squeeze Exit @ ₹1,100  : ₹-609,863.01 (-121.97% of notional!)
```

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **Why Institutional Desks Size Shorts Smaller Than Longs:** Because losing shorts self-expand in weight and gap upward on takeovers or squeezes, top long-short desks typically cap single short positions at `50–70%` of maximum single-long weight (e.g., max `5%` short vs. `8%` long) and enforce **hard stop-losses + MWPL/short-interest checks**.
- **Hard-to-Borrow (HTB) Trap:** Paying 25–40% annualized borrow on a crowded meme/retail short means the stock must fall 10% in a single quarter *just to pay your rent* while exposing you to a recall squeeze. If borrow exceeds `8–10%` annualized, either pass or express the bearish thesis via **defined-risk put spreads**!

---

## 4. Indian Market Reality: SEBI Rules, F&O & NSE SLBM

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

In the US or London, your prime broker lends you shares behind the scenes so you can short almost any mid-cap stock overnight in the cash market. **India does not work that way for standard cash delivery!** Under SEBI rules, if you sell shares you do not own in the NSE/BSE cash segment and fail to buy them back before `3:30 PM` (MIS intraday), your shares go into an **exchange auction penalty** where you can be billed up to `+20%` above closing price.

So how do institutional and quantitative desks actually run overnight short books in India? Through **three sanctioned vehicles**:
1. **Single-Stock Futures (SSF) & Index Futures (Nifty / Bank Nifty):** The primary workhorse for liquid ~180–200 F&O-eligible stocks. Highly liquid, margin-efficient, zero cash-auction risk — but comes in fixed **lot sizes**, expires monthly (requiring **rollover**), and is subject to **F&O Ban** when Market-Wide Position Limit (MWPL) crosses 95%.
2. **Listed Equity Options (Long Puts / Bear Put Spreads):** Caps worst-case squeeze loss automatically, works for binary catalysts, though requires managing theta decay and IV crush (Part VII).
3. **NSE SLBM (Securities Lending & Borrowing Mechanism):** Allows borrowing cash shares from institutional lenders (mutual funds/insurers) for 1 to 12 months so you can short delivery cash shares. Transparent exchange-cleared, though liquidity is concentrated in select names and lending fees fluctuate sharply.

### Step 2: Derive the Engine (Rollover Basis Math in Exact Decimal)

When shorting via Indian Single-Stock Futures, your carry depends on the **futures basis** (`Futures - Spot`):

```text
Monthly_Basis_Pct = (Futures_Price - Spot_Price) / Spot_Price
Short_Futures_Carry:
  - Contango (Futures > Spot, normal interest-rate carry): Short EARNS the basis!
  - Backwardation (Futures < Spot, heavy shorting / dividend): Short PAYS the basis!
```

Compare rolling a `₹10,00,000` short future across two regimes:
- **Normal Contango:** Spot `₹1,000`, Next-month Future `₹1,006` (`+0.60%/mo`). Shorting the future earns `+₹6,000/mo` (`+7.20%` annualized carry tailwind!).
- **Crowded Backwardation:** Spot `₹1,000`, Next-month Future `₹988` (`-1.20%/mo`). Rolling the short costs `-₹12,000/mo` (`-14.40%` annualized drag!).

```python
from decimal import Decimal, ROUND_HALF_UP

def short_futures_roll_carry(
    spot: Decimal,
    futures: Decimal,
    notional: Decimal,
) -> tuple[Decimal, Decimal, Decimal]:
    basis_pct = (futures - spot) / spot  # Positive = contango = tailwind for short
    monthly_carry = (notional * basis_pct).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    annualized_pct = (basis_pct * Decimal("1200")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return basis_pct * Decimal("100"), monthly_carry, annualized_pct

for label, fut in [("Normal Contango", Decimal("1006")), ("Crowded Backwardation", Decimal("988"))]:
    bp, mc, ann = short_futures_roll_carry(Decimal("1000"), fut, Decimal("1000000"))
    print(f"{label:<22} | Basis: {bp:>+6.2f}% | Monthly Carry: ₹{mc:>+9,.2f} | Annualized: {ann:>+6.2f}%")
```

Output:
```text
Normal Contango        | Basis:  +0.60% | Monthly Carry: ₹+6,000.00 | Annualized:  +7.20%
Crowded Backwardation  | Basis:  -1.20% | Monthly Carry: ₹-12,000.00 | Annualized: -14.40%
```

### Step 3: Break the Model (Edge Cases & Retail/Desk Myths)

- **F&O Ban Liquidity Trap (India):** If your short stock enters the NSE F&O ban period (MWPL > 95%), *no new positions* can be opened — you can only square off. During expiry week, trapped shorts scrambling to close before expiry can trigger sharp artificial squeezes. Monitor MWPL daily and exit or roll early if MWPL exceeds `80%`.
- **Lot-Size Granularity:** Unlike cash equities where you can short 37 shares, Indian SSFs trade in fixed lots (`~₹5–10 lakh` minimum notional per lot). Small accounts cannot properly diversify a 10-name SSF short book without blowing past gross leverage limits — use Nifty/Sector index futures or defined-risk put spreads until equity scales.

---

## Step 4: The Feynman Blank-Page Checkpoint

Put away the text and explain these four mechanics cleanly:

1. **River Current Analogy:** Explain how an 80/80 long-short book can earn `+8%` during a `-20%` Nifty bear market while a skilled long-only manager still loses `-16%`.
2. **Fake vs. True Neutrality:** Why can a `100% Long / 100% Short` portfolio (`0%` Net Dollar Exposure) still lose `7.5%` in a `10%` market drop?
3. **Self-Expanding Risk:** Why does a losing short become more dangerous every day it moves against you, whereas a losing long becomes less dangerous?
4. **Indian Overnight Shorting:** Contrast intraday MIS cash shorting (and auction risk) with Single-Stock Futures, Options, and NSE SLBM — including how futures contango vs. backwardation impacts short carry.

### Long-Short Book Risk Dashboard Architecture

```text
                    +-------------------------------------+
                    |     PORTFOLIO EQUITY (E = ₹1 Cr)    |
                    +------------------+------------------+
                                       |
               +-----------------------+-----------------------+
               v                                               v
    +---------------------+                         +---------------------+
    |  LONG BOOK (L, β_L) |                         | SHORT BOOK (S, β_S) |
    |  Quality + Tailwind |                         | Decay + Catalyst    |
    |  Max 8% / position  |                         | Max 5% / position   |
    +----------+----------+                         +----------+----------+
               |                                               |
               +-----------------------+-----------------------+
                                       v
              +-------------------------------------------------+
              |            BOOK EXPOSURE MONITOR                |
              |  Gross    = (L + S) / E       (Risk Footprint)  |
              |  Net INR  = (L - S) / E       (Currency Tilt)   |
              |  Net Beta = w_L·β_L - w_S·β_S (True Market Bet) |
              |  Carry    = SSF Basis / SLBM Fee / MWPL Gate    |
              +-------------------------------------------------+
```

---

## Tantra Verification Lab

### Lab Goal
Build a zero-float `decimal.Decimal` Long-Short Book Exposure & Beta-Neutrality Auditor that computes Gross Exposure, Net Exposure, Net Portfolio Beta, and `-10%` stress-test P&L across multi-position NSE books, and inspect `tantra-examples/examples/strategies/07_declarative_long_short.py`.

### Lab Code
```python
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

@dataclass(frozen=True)
class Position:
    symbol: str
    side: str          # "LONG" or "SHORT"
    notional: Decimal  # positive rupee value
    beta: Decimal

def audit_book(equity: Decimal, positions: list[Position], shock: Decimal = Decimal("-0.10")) -> None:
    long_val = sum((p.notional for p in positions if p.side == "LONG"), Decimal("0"))
    short_val = sum((p.notional for p in positions if p.side == "SHORT"), Decimal("0"))
    gross_pct = ((long_val + short_val) / equity) * Decimal("100")
    net_pct = ((long_val - short_val) / equity) * Decimal("100")

    beta_dollars = sum(
        (p.notional * p.beta if p.side == "LONG" else -p.notional * p.beta for p in positions),
        Decimal("0"),
    )
    net_beta = beta_dollars / equity
    shock_pnl = equity * net_beta * shock

    q2 = Decimal("0.01")
    print(f"Long: ₹{long_val:,.0f} | Short: ₹{short_val:,.0f}")
    print(f"Gross Exposure : {gross_pct.quantize(q2, ROUND_HALF_UP)}%")
    print(f"Net Exposure   : {net_pct.quantize(q2, ROUND_HALF_UP)}%")
    print(f"Net Port Beta  : {net_beta.quantize(q2, ROUND_HALF_UP)}")
    print(f"Beta Shock PnL : ₹{shock_pnl.quantize(q2, ROUND_HALF_UP):,.2f} (at {shock*100:.0f}% index move)")

book = [
    Position("NSE:HDFCBANK",   "LONG",  Decimal("3000000"), Decimal("1.10")),
    Position("NSE:LT",         "LONG",  Decimal("3000000"), Decimal("1.30")),
    Position("NSE:TCS",        "LONG",  Decimal("2000000"), Decimal("0.85")),
    Position("NSE:STRESSNBFC", "SHORT", Decimal("2500000"), Decimal("1.40")),
    Position("NSE:LEGACYCHEM", "SHORT", Decimal("2500000"), Decimal("1.00")),
]

audit_book(Decimal("10000000"), book)
```

### Expected Output
```text
Long: ₹8,000,000 | Short: ₹5,000,000
Gross Exposure : 130.00%
Net Exposure   : 30.00%
Net Port Beta  : 0.29
Beta Shock PnL : ₹-290,000.00 (at -10% index move)
```

Verify manually: Long beta-dollars = `30L×1.10 + 30L×1.30 + 20L×0.85 = 33L + 39L + 17L = 89L`. Short beta-dollars = `25L×1.40 + 25L×1.00 = 35L + 25L = 60L`. Net beta-dollars = `89L - 60L = +29L` -> `Net Beta = +0.29`!

### Perturbation Challenge
1. How much notional of `NSE:NIFTY_FUT` (`beta = Decimal("1.00")`) must you short to bring the portfolio's `Net Port Beta` from `+0.29` to exact `0.00`? Verify what happens to `Gross Exposure` and `Net Exposure` after adding that hedge.
2. What happens to `Beta Shock PnL` if `NSE:LT` and `NSE:HDFCBANK` keep their `1.30`/`1.10` betas while you replace the two shorts with defensive FMCG shorts (`beta = 0.55` each)?

### Hand-in Checklist
- [ ] Computed exact Gross, Net, and Net Portfolio Beta with `decimal.Decimal`.
- [ ] Solved the Nifty futures beta-hedge amount and verified `Net Port Beta == 0.00`.
- [ ] Inspected `tantra-examples/examples/strategies/07_declarative_long_short.py` for Tantra's declarative long-short construction.

---

## Practice Problems

1. **Exposure Basics:** A `₹2,00,00,000` (₹2 Cr) equity fund holds `₹1,80,00,000` in longs and `₹1,00,00,000` in shorts. Compute Gross Exposure and Net Exposure.
2. **Exact Beta-Neutral Sizing:** You manage `₹1,00,00,000` with a target Gross Exposure of `160%`. Your long basket has `beta_L = 1.20` and your short basket has `beta_S = 0.80`. Solve for the exact rupee long notional, rupee short notional, and resulting Net Dollar Exposure needed for `Net Beta = 0.00`.
3. **Alpha-Beta Attribution in a Bull Market:** Nifty rises `+15.00%`. Your book runs `w_L = 0.90` (`beta_L = 1.00`, `alpha_L = +3.00%`) and `w_S = 0.50` (`beta_S = 1.00`, short alpha `= +2.00%`, meaning the shorted stocks rose only `+13.00%`). Compute total portfolio return and split it into Alpha vs. Net Beta contribution.
4. **SLBM Carry vs. Target:** You short `₹8,00,000` of a mid-cap stock via NSE SLBM at a `15.00%` annualized lending fee, expecting a `-18.00%` drop over 90 days. Compute the borrow fee in rupees, gross profit if the target hits, and net profit after borrow (ignoring brokerage).
5. **Futures Rollover Drag:** You hold a `₹25,00,000` short in a Single-Stock Future trading in backwardation at `-0.80%` below spot. If you must roll at `-0.80%` every month for 4 months, what is your cumulative rollover drag in rupees and percentage?

### Solutions

1. `Gross = (1.80 + 1.00) / 2.00 = 140.00%`. `Net = (1.80 - 1.00) / 2.00 = +40.00%`.
2. Require `w_L + w_S = 1.60` and `1.20 × w_L = 0.80 × w_S` -> `w_S = 1.50 × w_L`.
   - `w_L + 1.50 × w_L = 1.60` -> `2.50 × w_L = 1.60` -> `w_L = 0.64` (`₹64,00,000`).
   - `w_S = 1.60 - 0.64 = 0.96` (`₹96,00,000`).
   - Check: `0.64 × 1.20 = 0.768`; `0.96 × 0.80 = 0.768` -> `Net Beta = 0.00`! Net Dollar Exposure = `64% - 96% = -32.00%`.
3. - Alpha contribution = `0.90 × 3.00% + 0.50 × 2.00% = 2.70% + 1.00% = +3.70%`.
   - Net Beta = `0.90 × 1.00 - 0.50 × 1.00 = +0.40`. Beta contribution = `0.40 × 15.00% = +6.00%`.
   - Total portfolio return = `+3.70% + 6.00% = +9.70%`.
4. Borrow fee = `8,00,000 × 0.15 × (90 / 365) = ₹29,589.04`. Gross profit = `8,00,000 × 0.18 = ₹1,44,000.00`. Net profit = `1,44,000 - 29,589.04 = ₹1,14,410.96` (`+14.30%` on short notional).
5. Monthly drag = `25,00,000 × 0.008 = ₹20,000`. Over 4 rolls = `-₹80,000` (`-3.20%` of short notional).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. A portfolio has `₹1.2 Cr` longs, `₹0.6 Cr` shorts, and `₹1.0 Cr` equity. What are Gross and Net Exposure? | 180% Gross, +60% Net | 120% Gross, +60% Net | 180% Gross, -60% Net | 60% Gross, 180% Net | A |
| 2. Why can a Dollar-Neutral book (`Long = Short`) still crash during a market selloff? | Brokerage fees double | High-beta longs minus low-beta shorts leaves large positive Net Beta | Short stocks cannot fall | Cash earns zero interest | B |
| 3. Which risk property is unique to short positions compared to longs? | Maximum loss is capped at -100% | Position weight shrinks as it loses | Theoretical loss is uncapped and weight *grows* as it loses | Shorts receive dividends | C |
| 4. What happens if you leave an unborrowed Indian cash-segment short open past 3:30 PM? | It automatically converts to a future | Exchange short-delivery auction with severe penalty | SEBI refunds your brokerage | It rolls free for 30 days | B |
| 5. When shorting Single-Stock Futures in normal contango (Futures > Spot), rollover basis is generally a: | Drag | Tailwind (short earns the positive basis) | Violation of MWPL | Zero-sum tax | B |
| 6. What triggers an NSE F&O ban period on a single stock? | P/E exceeds 50 | Market-Wide Position Limit (MWPL) crosses 95% | Price falls 5% | Earnings announcement | B |
| 7. In a `-20%` bear market, what happens to a beta-neutral book with `+4%` long alpha and `+6%` short alpha (80/80)? | Loses `-20%` | Breaks even at `0%` | Earns `+8.0%` | Loses `-16%` | C |

---

## Glossary

- **Alpha (`alpha`)**: Excess return generated by security selection independent of market direction.
- **Backwardation**: Futures trading below spot price; creates a negative rollover cost for short futures holders.
- **Beta-Neutral**: A long-short portfolio sized so beta-weighted longs equal beta-weighted shorts (`w_L·β_L = w_S·β_S`), eliminating first-order market direction risk.
- **Contango**: Futures trading above spot price (typically reflecting risk-free interest rates); creates a positive carry tailwind for short futures holders.
- **Dollar-Neutral**: Equal rupee/dollar notional on long and short books (`L = S`), which is *not* market-neutral unless both legs share identical beta.
- **Gross Exposure**: `(Long + Short) / Equity`; measures total capital deployed and leverage risk footprint.
- **MWPL (Market-Wide Position Limit)**: Exchange cap on aggregate F&O open interest in a single Indian stock; crossing 95% triggers an F&O ban prohibiting fresh positions.
- **Net Exposure**: `(Long - Short) / Equity`; measures directional tilt in currency terms.
- **NSE SLBM**: Securities Lending & Borrowing Mechanism allowing exchange-cleared share borrowing for overnight cash-market shorting in India.
- **Short Squeeze**: A rapid upward price spiral forced when heavily shorted shares rally and short sellers rush to buy back shares (or face lender recalls) simultaneously.

---

**Next:** [6.4 — Pairs Trading, Sector Relative Value & Cointegrated Spreads](04-pairs-relative-value.md)
