# 1.4 — Debt Instruments: T-Bills, G-Secs, Bonds, Debentures & Hybrids

> **Part I — Foundations of Capital Markets & Instruments** | **Focus:** Fixed-Income Contracts, Money Markets, Sovereign & Corporate Debt, Hybrids, Credit Ratings & the Price-Yield Seesaw | **PLO:** PLO-1 (Market Foundations), PLO-3 (Fixed Income & Macro Pricing) | **Prerequisites:** [1.1 — Money, Compounding & Decimal Math](01-math-compounding.md), [1.3 — Equities & Capital Stack](03-equities-corporate-actions.md).

## Learning Objectives

- Dissect any debt contract into its six structural components: principal, coupon, maturity, seniority, covenants, and collateral.
- Differentiate money-market instruments (91/182/364-day T-Bills, CP, CD, Call/Repo) from long-term sovereign bonds (Indian G-Secs, US Treasuries, SGBs).
- Compare corporate bond structures (secured/unsecured NCDs, zero-coupon bonds, FRNs, callable/putable bonds) and hybrid instruments (convertibles, preference shares, AT1 bonds).
- Interpret Indian and global credit rating scales (AAA to D; CRISIL, ICRA, CARE) and compute credit spreads over sovereign benchmarks.
- Prove mathematically why bond prices and market yields move in opposite directions like a seesaw (setting up full duration/convexity math in Chapter 2.3).

---

## 1. First-Principles Anatomy of a Debt Contract

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Buying a stock makes you a **part-owner** of a restaurant; buying a bond makes you the **landlord or lender** who lent the restaurant money. You do not care if the chef wins a Michelin star—you only care that the restaurant stays healthy enough to pay your rent on schedule and hand back your deposit on the final day.

Every bond or debenture—whether issued by the Government of India or Tata Motors—is a standardized legal IOU built from six Lego bricks:
1. **Principal / Face Value (Par):** The amount repaid at maturity (typically `₹100` for G-Secs, `₹1,000` or `₹1,00,000` for corporate NCDs).
2. **Coupon Rate:** The annual interest percentage paid on Face Value (fixed, floating, or zero).
3. **Maturity Date:** The deadline when principal must be returned.
4. **Seniority:** Your place in the bankruptcy waterfall (Senior Secured -> Senior Unsecured -> Subordinated -> Tier-1 Hybrid).
5. **Covenants:** Guardrail promises by the borrower—e.g., *"We will not borrow beyond 3x EBITDA"* (negative covenant) and *"We will submit audited financials quarterly"* (affirmative covenant).
6. **Collateral:** Specific physical assets (plant, land, receivables) pledged to back a **secured** bond; **unsecured** debt relies purely on the borrower's general creditworthiness.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Annual Coupon Payment:  C = Face_Value * Coupon_Rate
Current Yield:          CY = Annual_Coupon / Current_Market_Price
Bond Valuation (PV):    P = Sum_{t=1..N} [ C / (1 + y)^t ] + Face_Value / (1 + y)^N
```

```python
from decimal import Decimal

face = Decimal("1000")
coupon_rate = Decimal("0.08")
annual_coupon = face * coupon_rate
market_price = Decimal("960")

current_yield = (annual_coupon / market_price) * Decimal("100")
print(f"Annual Coupon: ₹{annual_coupon:.2f} | Current Yield @ ₹{market_price}: {current_yield:.2f}%")
```

Outputs:
- `Annual Coupon: ₹80.00 | Current Yield @ ₹960: 8.33%`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Current Yield equals my true annual return."** False! If you buy a 2-year `8%` bond at `₹960`, you earn `₹80/yr` in coupons **plus** a `₹40` capital gain when it matures at `₹1,000`. True total return is **Yield to Maturity (YTM)** (`~10.3%`), not Current Yield (`8.33%`).
- **Trap: "Secured" does not mean "Risk-Free."** If a distressed steel plant pledged as collateral takes 4 years to auction under IBC (Insolvency and Bankruptcy Code) and sells for 55 paise on the rupee, even secured bondholders take a haircut.

---

## 2. Money Markets & Sovereign Debt (T-Bills, CP/CD, Repo, G-Secs, Treasuries & SGBs)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a hospital's pharmacy divided into two shelves:
- **Shelf 1: Money Market (Maturity <= 1 Year)** — ultra-short-term cash parking with minimal price swings:
  - **T-Bills (Treasury Bills):** Government of India IOUs maturing in **91, 182, or 364 days**. They pay **no coupons**; instead, you buy them at a discount (say `₹98.30`) and receive `₹100.00` at maturity.
  - **Commercial Paper (CP):** Unsecured short-term IOU issued by top-rated corporations (7 days to 1 year) for working capital.
  - **Certificate of Deposit (CD):** Negotiable short-term deposit receipt issued by scheduled banks.
  - **Call Money / Repo / TREPS:** Overnight loans between banks and mutual funds. In a **Repo (Repurchase Agreement)**, Bank A lends cash overnight to Bank B and holds Bank B's G-Secs as collateral—if Bank B vanishes by morning, Bank A keeps the G-Secs!
- **Shelf 2: Sovereign Long-Term Debt (Maturity > 1 Year)** — the risk-free anchor of an entire economy:
  - **Indian G-Secs (Government Securities):** Issued by RBI on behalf of the Government of India (5 to 40 years), paying semi-annual fixed coupons. Zero domestic default risk because the sovereign controls INR currency issuance.
  - **US Treasuries:** The global risk-free benchmark—**T-Bills** (`<= 1 yr`), **T-Notes** (`2–10 yrs`), and **T-Bonds** (`20–30 yrs`).
  - **Sovereign Gold Bonds (SGBs):** Government of India securities denominated in grams of gold: redemption tracks market gold price, PLUS you earn `2.50%` p.a. fixed interest on the initial issue price (and capital gains at 8-year maturity are tax-exempt for individuals in India).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

Indian T-Bills are quoted on an annualized simple money-market yield basis (365-day year):

```text
T-Bill Annualized Yield:  Y_tbill = ((100 - P) / P) * (365 / days_to_maturity)
T-Bill Price from Yield:  P       = 100 / (1 + Y_tbill * (days_to_maturity / 365))
```

```python
from decimal import Decimal

# 91-day Government of India T-Bill issued at ₹98.30 (Par = ₹100)
par = Decimal("100")
price = Decimal("98.30")
days = Decimal("91")

tbill_yield = ((par - price) / price) * (Decimal("365") / days)
# Verify exact round-trip pricing
reconstructed_price = par / (Decimal("1") + tbill_yield * (days / Decimal("365")))

print(f"91-Day T-Bill Price:  ₹{price:.2f} -> Annualized Yield: {(tbill_yield * Decimal('100')).quantize(Decimal('0.01'))}%")
print(f"Round-trip Price:     ₹{reconstructed_price.quantize(Decimal('0.01'))}")
```

Outputs:
- `91-Day T-Bill Price:  ₹98.30 -> Annualized Yield: 6.94%`
- `Round-trip Price:     ₹98.30`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "Government G-Secs cannot lose money."** False! Zero *credit default risk* does NOT mean zero *price risk*. If you buy a 30-year G-Sec yielding `7%` and inflation pushes yields to `8.5%`, your G-Sec's market value drops roughly `-15%` to `-18%` immediately—even though India will never default!
- **Trap: Commercial Paper Liquidity Freezing.** CPs look "almost like T-Bills" in calm markets—until a credit shock (like India's 2018 IL&FS crisis) freezes rollover markets overnight, causing otherwise solvent borrowers to default on maturing CPs.

---

## 3. Corporate Bonds, Debentures, Hybrids & Credit Ratings

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Corporations cannot print money like a central bank, so lenders demand extra interest (**credit spread**) and custom contract clauses:
- **NCDs (Non-Convertible Debentures):** Pure corporate debt in India (secured or unsecured) that never turns into shares.
- **Zero-Coupon Bonds:** Issued at a deep discount (e.g., `₹680` today, pays `₹1,000` in 5 years, zero interim coupons)—high sensitivity to interest rate moves.
- **Floating-Rate Notes (FRNs):** Coupon resets every quarter (`Benchmark + Spread`, e.g., `RBI Repo + 150 bps`). Because the coupon floats up when market rates rise, an FRN's price stays glued near par!
- **Callable vs. Putable Bonds:**
  - **Callable:** The *issuer* holds the right to buy the bond back early. When rates fall, the issuer calls your juicy `10%` bond and forces you to reinvest at `7%`—so investors demand a **higher** yield upfront.
  - **Putable:** The *investor* holds the right to force early repayment. If rates spike, you hand the bond back at par—so investors accept a **lower** yield upfront.
- **Hybrids (Half-Debt, Half-Equity):**
  - **Convertible Debentures:** Bond + embedded option to convert into equity shares if the stock skyrockets.
  - **AT1 (Additional Tier-1) Perpetual Bonds:** Bank regulatory capital with **no maturity date**, optional coupons, and a deadly trapdoor: if the bank hits a regulatory crisis ("Point of Non-Viability"), regulators can **write AT1 bonds down to ₹0**—sometimes even before equity hits zero (as investors painfully learned in Yes Bank in 2020 and Credit Suisse in 2023!).

**Credit Ratings** (CRISIL, ICRA, CARE, India Ratings in India; S&P, Moody's, Fitch globally) grade default probability from **`AAA`** (highest safety), `AA`, `A`, `BBB` (lowest **Investment Grade**), down through `BB`, `B`, `C` (**Sub-Investment / High-Yield / Junk**) to **`D`** (Default).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Credit Spread (bps) = (Corporate_YTM - Same_Maturity_GSec_YTM) * 10000
Expected Credit Loss (approx) ~= Default_Probability * (1 - Recovery_Rate)
```

```python
from decimal import Decimal

gsec_5y = Decimal("0.0705")     # 7.05% 5Y Indian G-Sec
aaa_5y = Decimal("0.0775")      # 7.75% 5Y AAA Corporate NCD
bbb_5y = Decimal("0.1055")      # 10.55% 5Y BBB- Corporate NCD

spread_aaa_bps = (aaa_5y - gsec_5y) * Decimal("10000")
spread_bbb_bps = (bbb_5y - gsec_5y) * Decimal("10000")

# Does a 350 bps spread compensate for 4% annual default risk with 40% recovery?
p_default = Decimal("0.04")
recovery = Decimal("0.40")
expected_loss_bps = p_default * (Decimal("1") - recovery) * Decimal("10000")

print(f"5Y AAA Credit Spread:     {spread_aaa_bps:.0f} bps")
print(f"5Y BBB- Credit Spread:    {spread_bbb_bps:.0f} bps")
print(f"Expected Credit Loss:     {expected_loss_bps:.0f} bps -> Net Excess: {spread_bbb_bps - expected_loss_bps:.0f} bps")
```

Outputs:
- `5Y AAA Credit Spread:     70 bps`
- `5Y BBB- Credit Spread:    350 bps`
- `Expected Credit Loss:     240 bps -> Net Excess: 110 bps`

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "AAA bonds never default."** Ratings are backward-looking opinions paid for by the issuer—not guarantees! IL&FS was rated **`AAA`** mere weeks before defaulting in 2018. Always check leverage, cash flow coverage, and promoter governance alongside ratings.
- **Myth: "AT1 bank bonds are basically high-interest Fixed Deposits."** Catastrophically false! FDs have fixed maturity and DICGC insurance (`₹5 lakh`); AT1 bonds are perpetual equity-like loss-absorbing instruments that can go to zero overnight.

---

## 4. The Bond Price–Yield Seesaw (Previewing Chapter 2.3)

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Yesterday you bought a `₹1,000` government bond locked at an **`8%` coupon** (`₹80/year` for 3 years). Overnight, RBI hikes interest rates so brand-new `₹1,000` bonds pay **`10%`** (`₹100/year`).

Now you want to sell your old `8%` bond to your friend. Will your friend pay `₹1,000` for your `₹80/year` bond when the bank next door sells a `₹100/year` bond for `₹1,000`? Never! The ONLY way to convince your friend to buy your old `8%` bond is to **cut its price below `₹1,000`** (to a discount) so that the `₹80` coupons plus the extra profit at maturity equal a `10%` return.

Conversely, if new bonds fall to **`6%`**, everyone fights over your juicy `8%` bond and bids its price **above `₹1,000`** (to a premium). **Yields up -> Bond prices down. Yields down -> Bond prices up.** Like two kids on a seesaw!

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Bond Price(y) = Sum_{t=1..N} [ C / (1 + y)^t ] + Par / (1 + y)^N

If y == Coupon Rate  ->  Price == Par   (Trades at Par)
If y >  Coupon Rate  ->  Price <  Par   (Trades at Discount)
If y <  Coupon Rate  ->  Price >  Par   (Trades at Premium)
```

```python
from decimal import Decimal, ROUND_HALF_UP

def bond_price(face: Decimal, coupon_rate: Decimal, years: int, ytm: Decimal) -> Decimal:
    c = face * coupon_rate
    pv_coupons = sum(c / ((Decimal("1") + ytm) ** t) for t in range(1, years + 1))
    pv_face = face / ((Decimal("1") + ytm) ** years)
    return pv_coupons + pv_face

face = Decimal("1000")
coupon = Decimal("0.08")
q2 = Decimal("0.01")

for label, y in [("Yield falls to 6%", Decimal("0.06")), ("Yield at Par 8%", Decimal("0.08")), ("Yield jumps to 10%", Decimal("0.10"))]:
    p = bond_price(face, coupon, 3, y)
    pct_chg = ((p - face) / face) * Decimal("100")
    print(f"{label:20s} -> Price: ₹{p.quantize(q2, ROUND_HALF_UP):8.2f} ({pct_chg:+6.2f}%)")
```

Outputs:
- `Yield falls to 6%    -> Price: ₹ 1053.46 ( +5.35%)`
- `Yield at Par 8%      -> Price: ₹ 1000.00 ( +0.00%)`
- `Yield jumps to 10%   -> Price: ₹  950.26 ( -4.97%)`

Notice a subtle bonus gift: a `-200 bps` yield drop gave `+₹53.46`, whereas a `+200 bps` yield hike lost only `-₹49.74`. That curvature is **convexity**—we will derive it completely in Chapter 2.3!

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "If I hold a bond to maturity, rate hikes don't hurt me."** Accounting-wise you still receive `₹1,000` at maturity, so you avoid *realized* price loss—but economically you suffer real **opportunity cost** (stuck earning `8%` while everyone else earns `10%`).
- **Edge Case: Clean vs. Dirty Price.** Between coupon dates, a buyer must pay the seller the bond's quoted **Clean Price** PLUS **Accrued Interest** earned since the last coupon date (= **Dirty / Invoice Price**).

---

## Step 4: The Feynman Blank-Page Checkpoint

Close this chapter and explain the following cleanly out loud:

1. Why do T-Bills pay no coupons yet still generate positive annualized yield? Write the exact 365-day Indian T-Bill yield formula from memory.
2. Contrast a **Callable** bond, a **Floating-Rate Note**, and a bank **AT1 Perpetual Bond** in terms of who bears interest-rate risk and loss-absorption risk.
3. Explain the **Bond Price–Yield Seesaw** to a 12-year-old using the `8%` old bond vs. `10%` new bond story, without writing a single formula.

```text
  [ Market Interest Rates / Yields RISE ]
                    |
                    v
  [ New Bonds Pay Higher Coupons ] ---> [ Old Lower-Coupon Bonds Less Attractive ]
                    |
                    v
  [ Old Bond Market Price FALLS ]  (Discount widens until Old Bond YTM == New Market Yield)
```

---

## Tantra Verification Lab

### Lab Goal
Combine exact `Decimal` bond pricing across a full yield shock grid (`5%` to `11%`) with Tantra's `PaperSession` to simulate holding a fixed-income bond ETF/G-Sec position through a `+150 bps` RBI rate hike and measuring exact mark-to-market portfolio impact. Reference script: `tantra-examples/examples/basic/06_paper_trading.py`.

### Verified Python Code

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.paper import PaperSession
from tantra.instrument import InstrumentId

def price_annual_bond(face: Decimal, coupon_rate: Decimal, years: int, ytm: Decimal) -> Decimal:
    c = face * coupon_rate
    return sum(c / ((Decimal("1") + ytm) ** t) for t in range(1, years + 1)) + face / ((Decimal("1") + ytm) ** years)

# 1. Price a 10-Year 7.00% Indian G-Sec before and after a +150 bps yield shock
face = Decimal("100")
p_start = price_annual_bond(face, Decimal("0.07"), 10, Decimal("0.07")).quantize(Decimal("0.01"), ROUND_HALF_UP)
p_shock = price_annual_bond(face, Decimal("0.07"), 10, Decimal("0.085")).quantize(Decimal("0.01"), ROUND_HALF_UP)

# 2. Simulate holding 5,000 units of the 10Y G-Sec in PaperSession
session = PaperSession(cash=Decimal("1000000"), seed=14)
gsec = InstrumentId("GSEC10Y", "NSE")

session.set_market_price(gsec, p_start)
session.advance_to("2023-11-14T09:30:00Z")
session.place_order(gsec, "BUY", Decimal("5000"), order_type="LIMIT", limit_price=p_start)
session.advance_to("2023-11-14T09:31:00Z")
eq_before = session.equity()

# 3. RBI surprises with +150 bps yield jump -> mark position to new bond price
session.set_market_price(gsec, p_shock)
session.advance_to("2023-11-14T11:00:00Z")
eq_after = session.equity()
mtm_loss = eq_after - eq_before

print(f"10Y G-Sec Price @ 7.00%: ₹{p_start}")
print(f"10Y G-Sec Price @ 8.50%: ₹{p_shock} ({((p_shock - p_start) / p_start) * Decimal('100'):.2f}%)")
print(f"Portfolio Equity Before: ₹{eq_before}")
print(f"Portfolio Equity After:  ₹{eq_after} (MTM PnL: ₹{mtm_loss})")
```

### Expected Output
- `10Y G-Sec Price @ 7.00%: ₹100.00`
- `10Y G-Sec Price @ 8.50%: ₹90.16 (-9.84%)`
- `Portfolio Equity` drops by roughly `₹49,200` on a `₹5,00,000` sovereign position—proving concretely that zero credit risk does **not** mean zero mark-to-market price risk!

### Perturbation Challenge
Predict before running:
1. Change maturity from `10` years to `2` years (`years=2`) with the exact same `+150 bps` shock (`7.00% -> 8.50%`). Is the MTM loss larger or smaller? By roughly what factor (`~4x` smaller)?
2. Change maturity to `30` years (`years=30`). Does the bond drop more than `-15%`?
Run both perturbations and verify.

### Hand-in Checklist
- [ ] All bond prices and cash amounts use exact `Decimal` strings.
- [ ] Verified price-yield inverse relationship in both the formula and `PaperSession.equity()`.
- [ ] Completed the 2Y vs. 10Y vs. 30Y maturity sensitivity comparison.

---

## Practice Problems

1. **182-Day T-Bill Yield:** A 182-day Indian T-Bill with Par `₹100` is auctioned at `₹96.60`. Compute its annualized yield using the 365-day convention.
2. **Par / Premium / Discount:** A 2-year annual bond with Face `₹1,000` and `9%` coupon trades at a market YTM of `11%`. Compute its exact `Decimal` price. Does it trade at a premium or discount?
3. **Credit Spread:** A 3-year G-Sec yields `6.90%`, while a 3-year AA+ corporate NCD yields `7.85%`. What is the credit spread in basis points?
4. **Callable vs. Non-Callable:** Two otherwise identical 7-year AAA corporate bonds are issued on the same day. Bond A is callable after 3 years; Bond B is non-callable. Which bond must offer a higher yield at issue, and why?
5. **AT1 vs. Senior Secured:** If a bank enters severe regulatory distress and needs bail-in capital, compare the downside risk of its Senior Secured NCDs versus its AT1 Perpetual Bonds.

### Solutions

1. `((100 - 96.60) / 96.60) * (365 / 182) = (3.40 / 96.60) * 2.0054945 = 0.070587` = **`7.06%`**.
2. `P = 90 / 1.11 + 1090 / 1.11^2 = 81.0811 + 884.6685 = ₹965.75` -> trades at a **Discount** (since `YTM 11% > Coupon 9%`).
3. `(7.85% - 6.90%) = 0.95%` = **`95 bps`**.
4. **Bond A (Callable)** must offer a higher yield to compensate investors for the risk that the issuer calls the bond early when rates fall (reinvestment risk).
5. **AT1 bonds** carry far higher loss risk—coupons can be skipped permanently without triggering default, and regulators can write the principal down to `₹0` while senior secured bondholders remain protected by higher waterfall priority and collateral.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
|---|---|---|---|---|---|
| 1. How do Government of India T-Bills deliver return to investors? | Semi-annual coupons | Quarterly dividends | Issued at discount, redeemed at par | Equity conversion | C |
| 2. When market interest rates rise by 100 bps, existing fixed-coupon bond prices: | Rise | Fall | Stay fixed at par | Double | B |
| 3. Which bond structure has the LOWEST price sensitivity to sudden rate hikes? | 30-year Zero-Coupon Bond | 10-year Fixed G-Sec | Floating-Rate Note (FRN) | AT1 Perpetual Bond | C |
| 4. Which rating marks the lowest rung of Investment Grade? | AAA | A- | BBB | BB | C |
| 5. In a Repo transaction, the lender's overnight cash is protected by: | Equity shares | Sovereign/bond collateral | Promoter guarantees | Unsecured CPs | B |
| 6. Sovereign Gold Bonds (SGBs) pay how much fixed annual interest on initial issue price? | `0%` | `2.50%` | `6.00%` | `8.00%` | B |
| 7. Which instrument gives the *investor* the right to redeem early at par? | Callable bond | Putable bond | Zero-coupon bond | Commercial paper | B |

---

## Glossary

- **AT1 (Additional Tier-1) Bond:** Perpetual, subordinated bank hybrid debt that absorbs losses via coupon skips or full principal write-down during regulatory distress.
- **Commercial Paper (CP):** Short-term (<= 1 year), unsecured money-market debt issued by high-credit corporations.
- **Credit Spread:** Extra yield (in bps) a corporate bond pays above a same-maturity sovereign bond to compensate for default and liquidity risk.
- **G-Sec (Government Security):** Tradable long-term sovereign debt instrument issued by the RBI on behalf of the Government of India.
- **NCD (Non-Convertible Debenture):** Corporate fixed-income debt that cannot be converted into equity shares.
- **Repo (Repurchase Agreement):** Collateralized short-term borrowing where securities are sold with an agreement to repurchase them at a slightly higher price.
- **T-Bill (Treasury Bill):** Short-term (91, 182, or 364-day) zero-coupon sovereign obligation issued at a discount and redeemed at par.
- **YTM (Yield to Maturity):** Total annualized internal rate of return earned if a bond is bought at its current market price and held until maturity with all coupons reinvested at the same rate.

**Next:** [1.5 — Mutual Funds, NAV, ETFs, REITs/InvITs & Alternative Assets](05-funds-alternatives.md)
