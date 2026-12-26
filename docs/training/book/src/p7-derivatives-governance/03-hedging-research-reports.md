# 7.3 — Portfolio Hedging & Institutional Research Report Writing

> **Part VII:** Derivatives, Hedging, Research Output & SEBI Governance
> **Focus:** Beta-weighted index futures hedging, asymmetric tail hedging (protective puts vs zero-cost collars), institutional equity research report architecture (NIFM Ch 25/26/30/38 & IFMC #24/#48/#65/#67), and Investment Committee defense
> **PLO:** Compute exact futures/options hedges to dial portfolio beta dynamically, assemble a SEBI-compliant institutional research report with multi-method valuation, and defend an investment thesis under hostile IC questioning
> **Prerequisites:** [7.1 — Forwards & Futures](01-forwards-futures.md), [7.2 — Options Pricing & Strategies](02-options-pricing-strategies.md), and Fundamental Valuation from Parts III–IV

## Learning Objectives

- Calculate the exact number of **index futures contracts** needed to neutralize or dynamically dial a portfolio's **Beta** (e.g., from `1.20` down to `0.40`).
- Compare linear futures hedging against **asymmetric option tail hedges** (Protective Puts vs. **Zero-Cost Collars**) across cost, downside floor, and upside cap.
- Architect a complete **Institutional Equity Research Report** featuring a crisp **Page-1 Variant Perception**, 3-statement quality audit, **Multi-Method Valuation Bridge** (DCF + Comps + SOTP), 12-month catalyst timeline, and Bull/Base/Bear scenario matrix.
- Present and defend a stock thesis before a skeptical **Investment Committee (IC)** using pre-mortems, kill-switch triggers, and sensitivity tables.
- Build a quantitative **Stock Selection Scorecard** for consistent, repeatable alpha generation.

---

## Concept 1: Beta-Weighted Portfolio Hedging with Index Futures

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine you own a prized garden of 20 high-growth Indian stocks worth ₹5 crore. A big macro storm (say, a global rate shock or election panic) is brewing. You do **not** want to rip up your favorite plants (selling stocks triggers capital gains tax, massive bid-ask impact cost, and destroys long-term compounding).

Instead, you throw a **removable tarpaulin** over the garden: you short NIFTY Index Futures! If your garden is more sensitive than the average NIFTY stock—say it swings **1.2 times** as hard as NIFTY (**Portfolio Beta = 1.20**)—you need a tarp 20% larger than your garden's rupee value to fully block market swings. Or, if you only want to dial down storm exposure without turning off upside completely, you pull the tarp partway across—reducing Beta from `1.20` to `0.40`.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Optimal Futures Hedge Count:
  N_contracts = [ V_portfolio × (Beta_current - Beta_target) ] / (F_index × Lot_Size)

  Beta_target = 0.00  -->  Full Market-Neutral Hedge (isolates pure stock-selection alpha!)
  Beta_target < Beta_current  -->  Short N contracts (dial down risk)
  Beta_target > Beta_current  -->  Long |N| contracts (equitize cash / dial up risk)
```

Let's hedge a `₹5,00,00,000` (₹5 Cr) equity portfolio with `Beta_current = 1.20` using NIFTY Futures at `F = ₹24,000` (`Lot_Size = 75`, Notional = `₹18,00,000` per lot), and stress-test a `-10%` NIFTY crash (`24,000 -> 21,600`).

```python
from decimal import Decimal, ROUND_HALF_UP

V_port = Decimal("50000000")
beta_curr = Decimal("1.20")
F_idx = Decimal("24000")
lot_size = Decimal("75")
contract_notional = F_idx * lot_size
crash_pct = Decimal("-0.10")

for label, beta_tgt in [("Full Hedge (Beta=0.0)", Decimal("0.00")), ("Partial Hedge (Beta=0.4)", Decimal("0.40"))]:
    exact_n = (V_port * (beta_curr - beta_tgt)) / contract_notional
    n_lots = exact_n.quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    port_loss = V_port * beta_curr * crash_pct
    fut_gain = n_lots * lot_size * (F_idx * (-crash_pct))
    net_pnl = port_loss + fut_gain
    net_pct = (net_pnl / V_port) * Decimal("100")

    print(f"{label}: Short {n_lots} lots (exact {exact_n:.2f})")
    print(f"  -10% Crash -> Portfolio: ₹{port_loss:+,.0f} | Futures: ₹{fut_gain:+,.0f} | Net: ₹{net_pnl:+,.0f} ({net_pct:+.2f}%)")
```

Exact output:
- `Full Hedge (Beta=0.0): Short 33 lots (exact 33.33)` → `-10% Crash -> Portfolio: ₹-6,000,000 | Futures: ₹+5,940,000 | Net: ₹-60,000 (-0.12%)`
- `Partial Hedge (Beta=0.4): Short 22 lots (exact 22.22)` → `-10% Crash -> Portfolio: ₹-6,000,000 | Futures: ₹+3,960,000 | Net: ₹-2,040,000 (-4.08%)`

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Beta Instability & Tracking Error:** A mid-cap or small-cap portfolio hedged with large-cap NIFTY 50 futures suffers huge **cross-hedge basis risk**. In a mid-cap liquidity crunch, small-caps can drop `-18%` while NIFTY drops only `-5%`—the futures hedge barely cushions the blow.
- **Rolling Carry Cost & MTM Cash Drag:** If the market rallies `+15%`, your short futures suffer immediate daily MTM cash outflows while your long stock gains remain unrealized paper profits. Without dedicated liquid cash or pledged collateral buffer, a profitable portfolio can suffer a margin call!

---

## Concept 2: Asymmetric Tail Hedging with Options

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A short futures hedge cuts off losses *and* cuts off gains symmetrically. What if you want to keep your upside while putting a steel floor under crashes?
1. **Protective Put (Pure Insurance):** Buy OTM NIFTY Puts. Great protection, zero upside cap—**but** paying insurance every quarter bleeds 4%–6% of your portfolio every single year if no crash happens!
2. **Zero-Cost Collar (Trade Upside for Free Protection):** Finance your OTM Put by simultaneously **selling an OTM Call** on your portfolio. You give away extreme euphoria (gains above, say, +5% this quarter) in exchange for a **₹0 upfront downside floor** (capping losses at -4.17%). Institutions use collars around major risk events like elections or earnings cycles.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Suppose you run a `₹1,80,00,000` (₹1.8 Cr) Beta-1.0 portfolio (`10` NIFTY lot-equivalents at `24,000`). Compare 3-month hedging choices:
- **Protective Put:** Buy `10` lots of `23,000 PE` (-4.17% OTM) at `₹280`.
- **Zero-Cost Collar:** Buy `10` lots of `23,000 PE` at `₹280` AND Sell `10` lots of `25,200 CE` (+5.00% OTM) at `₹280`.

```python
from decimal import Decimal

V_port = Decimal("18000000")
S0 = Decimal("24000")
units = Decimal("750")  # 10 lots × 75
K_put, P_put = Decimal("23000"), Decimal("280")
K_call, P_call = Decimal("25200"), Decimal("280")

put_cost = P_put * units
print(f"Protective Put Upfront Cost: ₹{put_cost:,} ({(put_cost / V_port) * Decimal('100'):.2f}% per quarter)")
print(f"Zero-Cost Collar Net Cost:   ₹{(P_put - P_call) * units:,}\n")

for S_T in [Decimal("20000"), Decimal("24000"), Decimal("27000")]:
    port_pnl = (S_T - S0) * units
    put_payoff = max(K_put - S_T, Decimal("0")) * units
    call_oblig = -max(S_T - K_call, Decimal("0")) * units

    prot_put_net = port_pnl + put_payoff - put_cost
    collar_net = port_pnl + put_payoff + call_oblig
    print(f"NIFTY={S_T}: Unhedged=₹{port_pnl:+,.0f} | Prot.Put=₹{prot_put_net:+,.0f} | Collar=₹{collar_net:+,.0f}")
```

Exact output:
- `Protective Put Upfront Cost: ₹210,000 (1.17% per quarter)` | `Zero-Cost Collar Net Cost: ₹0`
- `NIFTY=20000: Unhedged=₹-3,000,000 | Prot.Put=₹-960,000 (-5.33%) | Collar=₹-750,000 (-4.17%)`
- `NIFTY=24000: Unhedged=₹+0 | Prot.Put=₹-210,000 (-1.17%) | Collar=₹+0 (0.00%)`
- `NIFTY=27000: Unhedged=₹+2,250,000 | Prot.Put=₹+2,040,000 (+11.33%) | Collar=₹+900,000 (+5.00%)`

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Put Skew Tax on Collars:** Because equity indices have steep Put Skew (OTM puts cost *more* IV than equidistant OTM calls), achieving a zero-cost collar often forces you to sell the Call closer to spot (giving up more upside) than the Put is far below spot.
- **Whipsaw / Slow Bleed:** Buying 5%-OTM monthly puts fails against a slow, grinding `-3%` per month bear market—every month the put expires worthless while your portfolio quietly bleeds `-15%` over 5 months!

---

## Concept 3: Institutional Research Report Architecture

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A bad retail stock report reads like a Wikipedia summary followed by *"Management is optimistic, target price +25%, BUY!"* An institutional research report (aligned with NIFM Modules Ch 25, 26, 30, 38 and IFMC #24, #48, #65, #67) reads like a **courtroom brief by a forensic detective**.

Every single portfolio manager asks one ruthless question within 30 seconds of opening Page 1: **What is your Variant Perception?** In plain English: *"What does the market currently believe, why is the market wrong, what hard evidence proves it, and what dated catalyst will force the market to admit it within 12 months?"*

### Step 2: Derive the Engine (Report Blueprint & Exact Decimal Valuation Bridge)

#### The 8-Section Institutional Research Report Standard

| Section | Core Purpose | Mandatory Evidence |
| :--- | :--- | :--- |
| **1. Page-1 Executive Summary** | Instant decision snapshot | Rating (Buy/Hold/Sell), CMP, 12M Target Price, Upside %, **3-bullet Variant Perception**, key financial table |
| **2. Business Model & Moat** | Why ROIC > WACC persists | Revenue drivers, unit economics, switching costs, Porter's 5 Forces, pricing power |
| **3. Macro & Sector Context** | Cycle tailwinds / headwinds | Industry TAM, capacity cycle, RBI/policy/input-cost sensitivity, market-share shift |
| **4. Financial & Quality Audit** | Verify earnings are real cash | 5Y historical + 3Y projected P&L/BS/CF, DuPont ROE, ROIC, CFO/EBITDA (>70%), receivable days |
| **5. Multi-Method Valuation Bridge** | Triangulate fair value | **DCF** (WACC + terminal growth sensitivity) + **Relative Comps** (EV/EBITDA, P/E) + **SOTP** (conglomerates) |
| **6. 12-Month Catalyst Timeline** | Why *now*, not in 5 years? | Dated milestones: plant commissioning, margin inflection, debt reduction, order book conversion |
| **7. Risks & Scenario Matrix** | Quantify downside & kill-switches | **Bull / Base / Bear** probability-weighted TP + explicit **Thesis Breakers** (triggers to exit) |
| **8. Mandatory SEBI Disclosures** | Regulatory compliance | RA Registration No., analyst certification, conflict/ownership disclosures, 12M price/rating chart |

Let's construct a **Probability-Weighted Multi-Method Valuation Bridge** for *Bharat Precision Components Ltd.* (`CMP = ₹1,000`):

```python
from decimal import Decimal, ROUND_HALF_UP

cmp = Decimal("1000")
# Method triangulation (Base Case)
dcf_val = Decimal("1280")
ev_ebitda_val = Decimal("1240")
pe_comp_val = Decimal("1260")
base_tp = (dcf_val * Decimal("0.50") + ev_ebitda_val * Decimal("0.30") + pe_comp_val * Decimal("0.20"))

# Scenario Matrix (Bear / Base / Bull)
scenarios = [
    ("Bear (Margin compression + delay)", Decimal("0.25"), Decimal("840")),
    ("Base (18% EPS CAGR, 22x fwd P/E)",  Decimal("0.55"), base_tp),
    ("Bull (Export win + 25x re-rating)", Decimal("0.20"), Decimal("1540")),
]

expected_tp = sum(prob * val for _, prob, val in scenarios)
upside_pct = ((expected_tp - cmp) / cmp) * Decimal("100")
reward_to_risk = (base_tp - cmp) / (cmp - Decimal("840"))

print(f"Triangulated Base TP:     ₹{base_tp.quantize(Decimal('0.01'))}")
print(f"Probability-Weighted TP:  ₹{expected_tp.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)} ({upside_pct:+.1f}%)")
print(f"Base-to-Bear Skew Ratio:  {reward_to_risk.quantize(Decimal('0.01'))}x")
```

Exact output:
- `Triangulated Base TP: ₹1264.00` (check: `640 + 372 + 252 = 1264`)
- `Probability-Weighted TP: ₹1213.20 (+21.3%)` (check: `210 + 695.20 + 308 = 1213.20`)
- `Base-to-Bear Skew Ratio: 1.65x`

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Target-Price Anchoring (Working Backwards):** Weak analysts decide "I like this stock, so I'll set Target Price = CMP × 1.25" and then fudge terminal growth from 4% to 6.5% until the spreadsheet spits out ₹1,250. Always lock WACC and terminal growth to macro guardrails (`g <= nominal GDP`) *before* looking at CMP.
- **The Value Trap (Cheap Without a Catalyst):** A stock trading at 6x P/E with deteriorating ROIC and zero capital allocation discipline can stay at 6x P/E for a decade. Without a dated catalyst, low multiples are a graveyard, not a thesis.

---

## Concept 4: Analyst Presentations, IC Defense & Consistent Stock Selection

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Pitching a stock to an Investment Committee (IC) is not a sales pitch—it is a **bridge stress-test**. The PMs trying to poke holes in your numbers are doing you a favor: it is infinitely cheaper for your thesis to break in a conference room than in the live portfolio.

Great analysts follow the **Steelman + Kill-Switch Rule**:
1. State the strongest possible **Bear Case** *before* the committee asks—proving you did not fall in love with your stock.
2. Answer hostile questions with **pre-computed sensitivity tables** (*"If raw material costs jump 200 bps, FY27 EBITDA drops 9% and Fair Value moves from ₹1,264 to ₹1,145—still +14.5% upside"*), never with vague adjectives (*"Management is confident"*).
3. Commit in writing to **3 objective Kill Switches** (e.g., *"Exit immediately if CFO/EBITDA falls below 60% for two quarters or promoter pledge exceeds 10%"*).

### Step 2: Derive the Engine (Consistent Stock Selection Scorecard)

Consistent institutional returns come from systematic multi-factor filtering rather than gut feelings. Below is a 100-point `Decimal` stock selection rubric combining Quality, Valuation, Revisions, and Governance:

```python
from decimal import Decimal

def score_stock(
    roic_pct: Decimal,
    cfo_ebitda_pct: Decimal,
    peg_ratio: Decimal,
    eps_rev_3m_pct: Decimal,
    promoter_pledge_pct: Decimal,
) -> tuple[Decimal, str]:
    # Hard Governance Kill-Switch
    if promoter_pledge_pct > Decimal("15") or cfo_ebitda_pct < Decimal("50"):
        return Decimal("0"), "REJECT (Governance / Cash Quality Kill-Switch)"

    s_quality = min(Decimal("35"), roic_pct * Decimal("1.4"))
    s_cash = min(Decimal("20"), cfo_ebitda_pct * Decimal("0.22"))
    s_val = max(Decimal("0"), min(Decimal("25"), (Decimal("2.5") - peg_ratio) * Decimal("16")))
    s_rev = max(Decimal("0"), min(Decimal("20"), Decimal("10") + eps_rev_3m_pct))
    total = (s_quality + s_cash + s_val + s_rev).quantize(Decimal("0.1"))
    verdict = "BUY CANDIDATE" if total >= Decimal("75") else "WATCHLIST"
    return total, verdict

score, verdict = score_stock(
    roic_pct=Decimal("22"),
    cfo_ebitda_pct=Decimal("82"),
    peg_ratio=Decimal("1.1"),
    eps_rev_3m_pct=Decimal("6"),
    promoter_pledge_pct=Decimal("0"),
)
print(f"Composite Score: {score}/100 -> {verdict}")
```

Exact output:
- `Composite Score: 87.2/100 -> BUY CANDIDATE` (`30.8 + 18.04 + 22.4 + 16.0 = 87.24 -> 87.2`)

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Commitment & Confirmation Bias:** Once an analyst publishes a high-conviction BUY report, ego pushes them to ignore red flags (auditor resignation, rising working capital days). Institutional desks assign a rotating **Devil's Advocate** reviewer to every thesis renewal.
- **Overfitting Factor Scores to One Cycle:** High-ROIC consumer staples dominate quality scorecards during slowdowns, while cyclical commodities score poorly right at the bottom of a capex trough. Always contextualize metrics against sector cycle dynamics.

---

## Step 4: The Feynman Blank-Page Checkpoint

1. A portfolio of `₹4 Cr` has Beta `1.35`. Without looking at the formula, derive from first principles how many NIFTY futures lots (`F = 24,000`, `Lot = 75`) you must short to reduce Beta to `0.50`.
2. Explain when an institutional PM should choose a **Zero-Cost Collar** over a **Short Futures Hedge** or a **Protective Put**.
3. What is **Variant Perception**, and why does an IC reject a 40-page report that accurately describes a great company but lacks one?
4. Sketch the end-to-end research-to-portfolio decision pipeline showing where Valuation, Catalyst, Kill-Switches, and Hedging connect.

### ASCII Pipeline: Institutional Research & Portfolio Hedge Architecture

```text
  [1. IDEA SCREEN] --> [2. QUALITY & FORENSIC AUDIT] --> [3. VARIANT PERCEPTION]
   Factor Scorecard      CFO/EBITDA, ROIC, Governance     Consensus vs. Evidence
                                                                   |
                                                                   v
  [6. RISK & HEDGE] <-- [5. IC DEFENSE & KILL-SWITCH] <-- [4. VALUATION BRIDGE]
   - Beta Futures Hedge   - Steelman Bear Case             - DCF + Comps + SOTP
   - Collar / Tail Put    - Sensitivity Table              - Bull/Base/Bear Matrix
   - Position Sizing      - Written Exit Triggers          - 12M Catalyst Timeline
```

---

## Tantra Verification Lab

**Lab Goal:** Estimate a portfolio's live **OLS Beta** against NIFTY using `tantra.quant.returns` and `tantra.quant.ols`, compute the exact `Decimal` NIFTY futures hedge lots to dial Beta down to `0.40`, and price a protective put hedge via `tantra.options.bs_price`. Also review `tantra-examples/examples/13_black_scholes_greeks.py` and `tantra-examples/examples/options/01_option_chain.py`.

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns, ols
from tantra.options import bs_price
from tantra_examples import SampleInstruments, synthetic_bars

# 1. Estimate empirical Portfolio Beta via Tantra OLS regression
nifty_bars = synthetic_bars(SampleInstruments.nifty(), count=60)
stock_bars = synthetic_bars(SampleInstruments.reliance(), count=60)

r_mkt = returns([Decimal(str(b.close)) for b in nifty_bars])
r_stk = returns([Decimal(str(b.close)) for b in stock_bars])

reg = ols(r_mkt, r_stk)
beta_est = Decimal(str(reg.slope)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# 2. Compute Dynamic Beta-Reduction Futures Hedge (Beta_est -> 0.40)
V_port = Decimal("50000000")
beta_target = Decimal("0.40")
F_nifty = Decimal("24000")
lot_size = Decimal("75")

delta_beta = max(beta_est - beta_target, Decimal("0"))
n_contracts = ((V_port * delta_beta) / (F_nifty * lot_size)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

# 3. Price 90-day 5% OTM Protective Put alternative via Tantra BSM
K_put = (F_nifty * Decimal("0.95")).quantize(Decimal("1"))
put_prem = Decimal(str(bs_price(F_nifty, K_put, Decimal("90") / Decimal("365"), Decimal("0.07"), Decimal("0.16"), "put")))
equiv_lots = (V_port * beta_est / (F_nifty * lot_size)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
put_budget = (put_prem * lot_size * equiv_lots).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

print(f"Estimated OLS Beta:      {beta_est}")
print(f"Futures Hedge (to 0.40): SHORT {n_contracts} NIFTY lots")
print(f"90D 5%-OTM Put (K={K_put}): ₹{put_prem.quantize(Decimal('0.01'))}/pt | Total Cost: ₹{put_budget:,}")
```

**Expected Output:**
- OLS returns a deterministic empirical slope `beta_est`, computes the exact rounded NIFTY futures lot count, and prices the 90-day 5%-OTM Put budget cleanly in `Decimal`.

**Perturbation Challenge:**
1. Change `beta_target` from `Decimal("0.40")` to `Decimal("0.00")` and compare the hedge notional and crash P&L.
2. Add a `bs_price(..., "call")` search loop (stepping strikes by `₹100`) to locate the exact OTM Call strike whose premium matches `put_prem`, turning the protective put into an automated **Zero-Cost Collar**.

**Hand-in Checklist:**
- [ ] Empirical Beta computed via `tantra.quant.ols` with zero floating-point literals.
- [ ] Futures hedge lots and protective put budget verified in exact `Decimal`.
- [ ] Drafted a 1-page Executive Summary + Bull/Base/Bear Valuation Bridge for one NSE Nifty 50 stock using the 8-section template.

---

## Practice Problems

1. **Full Beta Hedge:** A mutual fund holds `₹9,00,00,000` (₹9 Cr) in equities with `Beta = 1.10`. NIFTY Futures trades at `₹25,000` (lot size `75`). How many contracts must the manager short to achieve Beta `0.00`?
2. **Equitizing Cash (Raising Beta):** A fund has `₹10 Cr` AUM: `₹8 Cr` invested in Beta-`1.0` stocks and `₹2 Cr` sitting in idle cash (`Beta = 0.0`). What is the current portfolio Beta, and how many NIFTY futures (`F = ₹24,000`, `Lot = 75`) should be **bought** to bring overall portfolio Beta to `1.00`?
3. **Zero-Cost Collar Payoff:** Your Beta-1.0 portfolio worth `₹90,00,000` (`5` NIFTY lots at `24,000`) is collared with Long `23,200 PE @ ₹220` and Short `25,000 CE @ ₹220`. Compute exact net portfolio value at expiry if NIFTY finishes at `21,500`, `24,500`, and `26,500`.
4. **Probability-Weighted Target Price:** A company trades at `₹500`. Your Bear (30% prob) value is `₹380`, Base (50% prob) is `₹620`, and Bull (20% prob) is `₹780`. Calculate the expected target price, percentage upside, and Base-to-Bear reward/risk ratio.
5. **Kill-Switch Design:** Name three quantitative, auditable **Kill-Switch triggers** you would write into a Buy report on a leveraged manufacturing company before presenting to an Investment Committee.

### Solutions

1. Contract notional = `25,000 × 75 = ₹18,75,000`. `N = (9,00,00,000 × 1.10) / 18,75,000 = 9,90,00,000 / 18,75,000 = 52.8` → Short **53 lots**.
2. Current portfolio Beta = `(8/10) × 1.0 + (2/10) × 0.0 = 0.80`. To raise Beta from `0.80` to `1.00`: `N = (10,00,00,000 × 0.20) / (24,000 × 75) = 2,00,00,000 / 18,00,000 = 11.11` → Buy **11 lots**.
3. `5` lots = `375` NIFTY units; net premium = `₹0`.
   - At `21,500`: Floored at `23,200` → Value = `375 × 23,200 = ₹87,00,000` (`-₹3,00,000`).
   - At `24,500`: Between strikes → Value = `375 × 24,500 = ₹91,87,500` (`+₹1,87,500`).
   - At `26,500`: Capped at `25,000` → Value = `375 × 25,000 = ₹93,75,000` (`+₹3,75,000`).
4. Expected TP = `0.30 × 380 + 0.50 × 620 + 0.20 × 780 = 114 + 310 + 156 = ₹580.00` (`+16.0%` upside). Base-to-Bear skew = `(620 - 500) / (500 - 380) = 120 / 120 = 1.00x`.
5. Examples: (a) Net Debt / EBITDA exceeds `3.5x` for two consecutive quarters; (b) Trailing 12-month CFO / EBITDA drops below `55%`; (c) Unexplained auditor resignation, qualified audit opinion, or promoter share pledge rising above `15%`.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. Shorting `N = (V × Beta) / (F × Lot)` index futures sets portfolio Beta to: | `1.0` | `0.0` | `-1.0` | `Beta / 2` | **B** |
| 2. What is the main drawback of hedging a small-cap portfolio with NIFTY 50 futures? | Zero margin required | Cross-hedge basis & tracking risk | Illegal under SEBI | Unlimited dividends | **B** |
| 3. How does a **Zero-Cost Collar** fund its downside Protective Put? | Borrowing from RBI | Selling an OTM Call | Selling the underlying stock | Shorting futures | **B** |
| 4. What belongs on **Page 1** of an institutional equity research report? | 10-year raw footnotes | Variant Perception, Rating & Target Price | Office directions | Only technical charts | **B** |
| 5. Why use DCF + Relative Comps + SOTP together? | To inflate target price | To triangulate value & expose assumption flaws | To avoid math | Required by exchanges | **B** |
| 6. What is a **Kill Switch** in an IC pitch? | Exchange circuit breaker | Pre-committed factual trigger that invalidates the thesis | Stop-loss at 1% | Deleting the Excel model | **B** |
| 7. Which red flag most strongly signals fake accounting earnings? | High ROIC | Rising dividends | Persistent CFO/EBITDA < 40% | Low P/E ratio | **C** |

---

## Glossary

- **Basis Risk (Cross-Hedge):** Mismatch between the price movement of a hedged portfolio and the index futures contract used to hedge it.
- **Catalyst Timeline:** Dated sequence of upcoming corporate or macro events expected to close the gap between market price and intrinsic value.
- **Equitization:** Buying index futures against idle cash holdings so a fund maintains target equity Beta without rushing illiquid stock purchases.
- **Kill Switch (Thesis Breaker):** Objective, pre-committed fundamental condition that forces an exit regardless of price emotion.
- **Protective Put:** Purchasing OTM Put options against a long portfolio to establish a hard downside floor while retaining uncapped upside.
- **Sum-of-the-Parts (SOTP):** Valuation methodology valuing each distinct business vertical of a conglomerate on its own appropriate multiple/DCF before subtracting net debt.
- **Variant Perception:** A well-evidenced investment view that differs meaningfully from what current market prices imply—and is proved right by upcoming catalysts.
- **Zero-Cost Collar:** Simultaneous purchase of an OTM Put and sale of an OTM Call of equal premium, trading away upside above the Call strike to finance a downside floor.

---

**Next:** [7.4 — SEBI Regulatory Ecosystem, Compliance & Professional Ethics](04-sebi-regulation-ethics.md)
